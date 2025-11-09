"""Pydantic schemas for request/response validation."""

from typing import List, Optional, Literal
from pydantic import BaseModel, Field, field_validator


class RedditItem(BaseModel):
    """Reddit post item with sentiment and keywords."""
    subreddit: str
    id: str
    title: str
    url: str
    author: str
    score: int
    num_comments: int
    created_utc: int
    summary: Optional[str] = None
    sentiment: Literal['positive', 'neutral', 'negative']
    sentiment_score: float = Field(..., ge=-1.0, le=1.0)
    keywords: List[str] = Field(default_factory=list)


class SubredditAggregate(BaseModel):
    """Aggregate statistics for a subreddit."""
    average_sentiment_score: float
    stdev: float
    n: int
    top_keywords: List[str]


class AnalyzeRequest(BaseModel):
    """Request model for analyze endpoint."""
    subreddits: List[str] = Field(
        ...,
        min_length=1,
        max_length=10,
        description="List of subreddit names (without r/ prefix)"
    )
    timeRange: Literal['day', 'week', 'month'] = Field(
        default='week',
        description="Time range for top posts"
    )
    limit: int = Field(
        default=20,
        ge=1,
        le=100,
        description="Number of posts to fetch per subreddit"
    )
    summarize: bool = Field(
        default=True,
        description="Generate AI summary using OpenAI"
    )

    @field_validator('subreddits')
    @classmethod
    def clean_subreddits(cls, v: List[str]) -> List[str]:
        """Clean and validate subreddit names."""
        cleaned = []
        for sub in v:
            # Remove r/ prefix if present
            sub = sub.strip().lower()
            if sub.startswith('r/'):
                sub = sub[2:]
            if sub and sub not in cleaned:  # Deduplicate
                cleaned.append(sub)

        if not cleaned:
            raise ValueError("At least one valid subreddit required")

        return cleaned

    class Config:
        json_schema_extra = {
            "example": {
                "subreddits": ["python", "programming", "webdev"],
                "timeRange": "week",
                "limit": 25,
                "summarize": True
            }
        }


class AnalyzeResponse(BaseModel):
    """Response model for analyze endpoint."""
    items: List[RedditItem]
    aggregate: dict[str, SubredditAggregate]

    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "subreddit": "python",
                        "id": "abc123",
                        "title": "Python 3.12 Released!",
                        "url": "https://www.reddit.com/r/python/comments/abc123/",
                        "author": "pythondev",
                        "score": 1500,
                        "num_comments": 250,
                        "created_utc": 1704067200,
                        "summary": "Python 3.12 brings new features...",
                        "sentiment": "positive",
                        "sentiment_score": 0.8,
                        "keywords": ["python", "release", "features", "performance"]
                    }
                ],
                "aggregate": {
                    "python": {
                        "average_sentiment_score": 0.45,
                        "stdev": 0.25,
                        "n": 25,
                        "top_keywords": ["python", "django", "flask", "async"]
                    },
                    "programming": {
                        "average_sentiment_score": 0.32,
                        "stdev": 0.30,
                        "n": 25,
                        "top_keywords": ["javascript", "react", "api", "web"]
                    }
                }
            }
        }


class HealthResponse(BaseModel):
    """Health check response."""
    ok: bool
    openai_available: bool = False


class ErrorResponse(BaseModel):
    """Error response model."""
    detail: str
    status_code: int

    class Config:
        json_schema_extra = {
            "example": {
                "detail": "Failed to fetch Reddit data",
                "status_code": 400
            }
        }
