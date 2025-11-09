"""OpenAI-powered post summarization with fallback."""

from typing import Optional
from openai import AsyncOpenAI
import logging

logger = logging.getLogger(__name__)


class PostSummarizer:
    """OpenAI-based summarizer for Reddit posts with fallback."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize OpenAI client.

        Args:
            api_key: OpenAI API key (None if not available)
        """
        self.api_key = api_key
        self.client = None

        if self.api_key:
            self.client = AsyncOpenAI(api_key=self.api_key)
            logger.info("OpenAI summarization enabled")
        else:
            logger.info("OpenAI API key not set, using fallback summaries")

    def is_available(self) -> bool:
        """Check if OpenAI API is configured."""
        return self.client is not None

    async def summarize_title(self, title: str, selftext: str = "") -> str:
        """
        Summarize a Reddit post title (and optionally selftext).

        If OpenAI is available, generates a concise summary (≤20 words).
        Otherwise, falls back to truncating the title (≤160 chars).

        Args:
            title: Post title
            selftext: Post selftext (optional)

        Returns:
            Summary string (always returns a value)
        """
        # Fallback: truncate title to 160 chars
        if not self.is_available():
            return title[:160] + "..." if len(title) > 160 else title

        # Try OpenAI summarization
        try:
            # Combine title and selftext for context
            text = f"{title}\n\n{selftext}" if selftext else title

            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a concise summarizer. Summarize Reddit posts in 20 words or less."
                    },
                    {
                        "role": "user",
                        "content": f"Summarize this Reddit post in ≤20 words:\n\n{text[:500]}"
                    }
                ],
                max_tokens=50,
                temperature=0.5
            )

            summary = response.choices[0].message.content.strip()
            return summary

        except Exception as e:
            # Log error and use fallback
            logger.warning(f"OpenAI summarization failed, using fallback: {e}")
            return title[:160] + "..." if len(title) > 160 else title
