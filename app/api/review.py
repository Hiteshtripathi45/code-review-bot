import uuid
from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.schemas import ReviewRequest, ReviewResponse
from app.services.review_service import review_code
from app.services.github_service import fetch_code_from_github

router = APIRouter()

# Simple in-memory history
review_history: dict = {}


@router.post("/review", response_model=ReviewResponse)
async def create_review(request: ReviewRequest):
    """
    Review code from raw text or GitHub URL.

    - Paste raw code directly, OR
    - Provide a GitHub file URL (blob or raw)
    - Optionally specify language and focus area
    """
    code = request.code
    filename = None

    if not code and not request.github_url:
        raise HTTPException(400, "Provide either 'code' or 'github_url'")

    # Fetch from GitHub if URL provided
    if request.github_url:
        try:
            code, filename = await fetch_code_from_github(request.github_url)
        except ValueError as e:
            raise HTTPException(400, str(e))
        except Exception as e:
            raise HTTPException(502, f"Failed to fetch from GitHub: {str(e)}")

    if not code or len(code.strip()) < 10:
        raise HTTPException(422, "Code is too short to review")

    # Run the review agent
    try:
        result = await review_code(
            code=code,
            language=request.language or "",
            focus=request.focus or "",
        )
    except Exception as e:
        raise HTTPException(500, f"Review failed: {str(e)}")

    review_id = str(uuid.uuid4())[:8]
    lines = len(code.splitlines())

    response = ReviewResponse(
        review_id=review_id,
        filename=filename,
        lines_analyzed=lines,
        result=result,
    )

    # Store in history
    review_history[review_id] = response

    return response


@router.get("/reviews")
async def list_reviews():
    """Get recent review history."""
    return {
        "total": len(review_history),
        "reviews": [
            {
                "id": rid,
                "filename": r.filename,
                "score": r.result.overall_score,
                "language": r.result.language,
                "issues_count": len(r.result.issues),
            }
            for rid, r in list(review_history.items())[-10:]
        ],
    }


@router.get("/reviews/{review_id}", response_model=ReviewResponse)
async def get_review(review_id: str):
    """Get a specific review by ID."""
    review = review_history.get(review_id)
    if not review:
        raise HTTPException(404, "Review not found")
    return review
