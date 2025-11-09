"""Sentiment analysis using VADER and keyword extraction."""

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from typing import Dict, List, Literal
from collections import Counter
import re
import numpy as np
from schemas import RedditItem, SubredditAggregate


# Common English stopwords to filter out
STOPWORDS = {
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours',
    'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself',
    'it', 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which',
    'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be',
    'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an',
    'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until', 'while', 'of', 'at', 'by',
    'for', 'with', 'about', 'against', 'between', 'into', 'through', 'during', 'before',
    'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over',
    'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why',
    'how', 'all', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor',
    'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 'will', 'just',
    'don', 'should', 'now'
}


class SentimentAnalyzer:
    """VADER-based sentiment analyzer with keyword extraction."""

    def __init__(self):
        """Initialize VADER sentiment analyzer."""
        self.analyzer = SentimentIntensityAnalyzer()

    def extract_keywords(self, text: str, max_keywords: int = 8) -> List[str]:
        """
        Extract keywords from text by tokenizing and removing stopwords.

        Args:
            text: Text to extract keywords from
            max_keywords: Maximum number of keywords to return

        Returns:
            List of keywords sorted by frequency
        """
        # Tokenize: split on non-alphanumeric, lowercase
        tokens = re.findall(r'\b[a-z]{2,}\b', text.lower())

        # Filter stopwords and count frequency
        filtered = [t for t in tokens if t not in STOPWORDS and len(t) > 2]
        counter = Counter(filtered)

        # Return top keywords
        return [word for word, _ in counter.most_common(max_keywords)]

    def get_sentiment_label(self, compound: float) -> Literal['positive', 'neutral', 'negative']:
        """
        Map VADER compound score to sentiment label.

        Uses ±0.05 thresholds as per VADER recommendations.

        Args:
            compound: VADER compound score (-1 to 1)

        Returns:
            Sentiment label
        """
        if compound >= 0.05:
            return 'positive'
        elif compound <= -0.05:
            return 'negative'
        else:
            return 'neutral'

    def analyze_post(self, post_data: Dict) -> tuple[Literal['positive', 'neutral', 'negative'], float, List[str]]:
        """
        Analyze sentiment and extract keywords from a Reddit post.

        Args:
            post_data: Post dictionary from Reddit API

        Returns:
            Tuple of (sentiment_label, sentiment_score, keywords)
        """
        # Analyze title sentiment
        title = post_data.get('title', '')
        selftext = post_data.get('selftext', '')

        # Combine title and selftext for sentiment (title weighted more)
        text_for_sentiment = f"{title} {title} {selftext}"  # Title appears twice for emphasis
        scores = self.analyzer.polarity_scores(text_for_sentiment)
        compound = scores['compound']

        # Get label
        label = self.get_sentiment_label(compound)

        # Extract keywords from title only
        keywords = self.extract_keywords(title)

        return label, compound, keywords

    def calculate_aggregates(
        self,
        posts: List[RedditItem],
        subreddit: str
    ) -> SubredditAggregate:
        """
        Calculate aggregate statistics for a subreddit.

        Args:
            posts: List of analyzed posts for this subreddit
            subreddit: Subreddit name

        Returns:
            SubredditAggregate with statistics
        """
        subreddit_posts = [p for p in posts if p.subreddit.lower() == subreddit.lower()]

        if not subreddit_posts:
            return SubredditAggregate(
                average_sentiment_score=0.0,
                stdev=0.0,
                n=0,
                top_keywords=[]
            )

        # Calculate sentiment statistics
        sentiment_scores = [p.sentiment_score for p in subreddit_posts]
        avg_sentiment = float(np.mean(sentiment_scores))
        stdev = float(np.std(sentiment_scores))

        # Aggregate keywords
        all_keywords = []
        for post in subreddit_posts:
            all_keywords.extend(post.keywords)

        keyword_counter = Counter(all_keywords)
        top_keywords = [word for word, _ in keyword_counter.most_common(10)]

        return SubredditAggregate(
            average_sentiment_score=round(avg_sentiment, 4),
            stdev=round(stdev, 4),
            n=len(subreddit_posts),
            top_keywords=top_keywords
        )
