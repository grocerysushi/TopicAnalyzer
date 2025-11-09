"""FastAPI application for Reddit Topic Analyzer."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from typing import Dict

from schemas import AnalyzeRequest, AnalyzeResponse, HealthResponse, RedditItem
from reddit import RedditClient
from analyzer import SentimentAnalyzer
from summarizer import PostSummarizer
from config import get_settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Global instances
reddit_client: RedditClient | None = None
sentiment_analyzer: SentimentAnalyzer | None = None
post_summarizer: PostSummarizer | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup resources."""
    global reddit_client, sentiment_analyzer, post_summarizer

    # Startup
    logger.info("Initializing Reddit Topic Analyzer...")

    # Load settings
    try:
        settings = get_settings()

        # Log credential status (never print actual secrets)
        logger.info(f"Reddit client ID: {'set' if settings.reddit_client_id else 'missing'}")
        logger.info(f"Reddit client secret: {'set' if settings.reddit_client_secret else 'missing'}")
        logger.info(f"OpenAI API key: {'set' if settings.openai_api_key else 'missing'}")

        # Initialize clients
        reddit_client = RedditClient(
            client_id=settings.reddit_client_id,
            client_secret=settings.reddit_client_secret,
            user_agent=settings.reddit_user_agent
        )

        sentiment_analyzer = SentimentAnalyzer()
        post_summarizer = PostSummarizer(api_key=settings.openai_api_key)

        logger.info("Application startup complete")

    except Exception as e:
        logger.error(f"Failed to initialize application: {e}", exc_info=True)
        raise

    yield

    # Shutdown
    logger.info("Application shutdown")


# Create FastAPI app
app = FastAPI(
    title="Reddit Topic Analyzer API",
    description="Analyze Reddit topics across subreddits with sentiment analysis and AI summarization",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_origins_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Reddit Topic Analyzer API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        ok=True,
        openai_available=post_summarizer.is_available() if post_summarizer else False
    )


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_topics(request: AnalyzeRequest):
    """
    Analyze Reddit topics across multiple subreddits.

    Fetches top posts from specified subreddits, performs sentiment analysis,
    extracts keywords, and generates summaries.

    Args:
        request: AnalyzeRequest with subreddits, time range, limit, and options

    Returns:
        AnalyzeResponse with analyzed posts and aggregates per subreddit

    Raises:
        HTTPException: If request fails
    """
    try:
        logger.info(
            f"Analyzing {len(request.subreddits)} subreddits: {request.subreddits} "
            f"(time={request.timeRange}, limit={request.limit}, summarize={request.summarize})"
        )

        # Fetch posts from all subreddits
        posts = await reddit_client.get_multiple_subreddits(
            subreddits=request.subreddits,
            time_range=request.timeRange,
            limit=request.limit
        )

        if not posts:
            logger.warning("No posts found for any subreddit")
            return AnalyzeResponse(items=[], aggregate={})

        logger.info(f"Fetched {len(posts)} total posts")

        # Analyze each post
        analyzed_items: list[RedditItem] = []

        for post in posts:
            # Sentiment analysis and keyword extraction
            sentiment_label, sentiment_score, keywords = sentiment_analyzer.analyze_post(post)

            # Generate summary if requested
            summary = None
            if request.summarize:
                summary = await post_summarizer.summarize_title(
                    post['title'],
                    post.get('selftext', '')
                )

            # Create RedditItem
            item = RedditItem(
                subreddit=post['subreddit'],
                id=post['id'],
                title=post['title'],
                url=post['url'],
                author=post['author'],
                score=post['score'],
                num_comments=post['num_comments'],
                created_utc=post['created_utc'],
                summary=summary,
                sentiment=sentiment_label,
                sentiment_score=sentiment_score,
                keywords=keywords
            )

            analyzed_items.append(item)

        logger.info(f"Analyzed {len(analyzed_items)} posts")

        # Calculate aggregates per subreddit
        aggregates: Dict[str, any] = {}
        unique_subreddits = set(item.subreddit for item in analyzed_items)

        for subreddit in unique_subreddits:
            aggregate = sentiment_analyzer.calculate_aggregates(analyzed_items, subreddit)
            aggregates[subreddit] = aggregate

        logger.info(f"Calculated aggregates for {len(aggregates)} subreddits")

        return AnalyzeResponse(
            items=analyzed_items,
            aggregate=aggregates
        )

    except ValueError as e:
        # Validation errors (e.g., invalid subreddit)
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        # Unexpected errors
        logger.error(f"Unexpected error: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(app, host="0.0.0.0", port=settings.port)
