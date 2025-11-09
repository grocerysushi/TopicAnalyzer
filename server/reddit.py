"""Reddit OAuth client using httpx for async operations."""

import httpx
from typing import Dict, List, Literal
import logging

logger = logging.getLogger(__name__)


class RedditClient:
    """Async OAuth client for Reddit API."""

    def __init__(self, client_id: str, client_secret: str, user_agent: str):
        """
        Initialize Reddit OAuth client.

        Args:
            client_id: Reddit app client ID
            client_secret: Reddit app client secret
            user_agent: User agent string
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.user_agent = user_agent
        self.access_token: str | None = None
        self.timeout = httpx.Timeout(30.0, connect=10.0)
        self.base_url = "https://oauth.reddit.com"

    async def authenticate(self) -> None:
        """
        Authenticate with Reddit OAuth and get access token.

        Raises:
            httpx.HTTPError: If authentication fails
        """
        auth = (self.client_id, self.client_secret)
        headers = {"User-Agent": self.user_agent}
        data = {"grant_type": "client_credentials"}

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                "https://www.reddit.com/api/v1/access_token",
                auth=auth,
                headers=headers,
                data=data
            )
            response.raise_for_status()
            token_data = response.json()
            self.access_token = token_data["access_token"]
            logger.info("Reddit OAuth authentication successful")

    async def _make_request(self, endpoint: str, params: Dict = None) -> Dict:
        """
        Make authenticated request to Reddit API.

        Args:
            endpoint: API endpoint (e.g., '/r/python/top')
            params: Query parameters

        Returns:
            JSON response data

        Raises:
            httpx.HTTPError: If request fails
        """
        if not self.access_token:
            await self.authenticate()

        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "User-Agent": self.user_agent
        }

        url = f"{self.base_url}{endpoint}"

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, headers=headers, params=params or {})

            # Handle rate limiting
            if response.status_code == 429:
                logger.warning("Rate limited by Reddit API")
                raise httpx.HTTPError("Reddit API rate limit exceeded")

            # Re-authenticate if token expired
            if response.status_code == 401:
                logger.info("Token expired, re-authenticating...")
                await self.authenticate()
                headers["Authorization"] = f"Bearer {self.access_token}"
                response = await client.get(url, headers=headers, params=params or {})

            response.raise_for_status()
            return response.json()

    async def get_top_posts(
        self,
        subreddit: str,
        time_range: Literal['day', 'week', 'month'] = 'week',
        limit: int = 25
    ) -> List[Dict]:
        """
        Fetch top posts from a subreddit.

        Args:
            subreddit: Subreddit name (without r/ prefix)
            time_range: Time range for top posts
            limit: Number of posts to fetch (max 100)

        Returns:
            List of post dictionaries

        Raises:
            httpx.HTTPError: If request fails
        """
        endpoint = f"/r/{subreddit}/top"
        params = {
            "t": time_range,
            "limit": min(limit, 100),
            "raw_json": 1  # Prevent HTML entity encoding
        }

        try:
            data = await self._make_request(endpoint, params)
            posts = []

            children = data.get('data', {}).get('children', [])
            for child in children:
                if child.get('kind') == 't3':  # Post type
                    post_data = child.get('data', {})

                    # Skip removed/deleted posts
                    if post_data.get('removed_by_category') or post_data.get('author') == '[deleted]':
                        continue

                    posts.append({
                        'id': post_data.get('id', ''),
                        'title': post_data.get('title', ''),
                        'author': post_data.get('author', '[deleted]'),
                        'subreddit': post_data.get('subreddit', ''),
                        'url': f"https://reddit.com{post_data.get('permalink', '')}",
                        'score': post_data.get('score', 0),
                        'num_comments': post_data.get('num_comments', 0),
                        'created_utc': int(post_data.get('created_utc', 0)),
                        'selftext': post_data.get('selftext', ''),
                        'link_flair_text': post_data.get('link_flair_text', ''),
                    })

            logger.info(f"Fetched {len(posts)} posts from r/{subreddit}")
            return posts

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                logger.error(f"Subreddit r/{subreddit} not found")
                raise ValueError(f"Subreddit '{subreddit}' does not exist")
            elif e.response.status_code == 403:
                logger.error(f"Access forbidden to r/{subreddit}")
                raise ValueError(f"Subreddit '{subreddit}' is private or banned")
            raise

    async def get_multiple_subreddits(
        self,
        subreddits: List[str],
        time_range: Literal['day', 'week', 'month'] = 'week',
        limit: int = 25
    ) -> List[Dict]:
        """
        Fetch top posts from multiple subreddits.

        Args:
            subreddits: List of subreddit names
            time_range: Time range for top posts
            limit: Number of posts per subreddit

        Returns:
            Combined list of posts from all subreddits

        Raises:
            httpx.HTTPError: If any request fails
        """
        all_posts = []

        for subreddit in subreddits:
            try:
                posts = await self.get_top_posts(subreddit, time_range, limit)
                all_posts.extend(posts)
            except ValueError as e:
                # Log but don't fail if one subreddit has issues
                logger.warning(f"Skipping r/{subreddit}: {e}")
                continue

        return all_posts
