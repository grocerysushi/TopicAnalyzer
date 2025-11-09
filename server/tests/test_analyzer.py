"""Tests for sentiment analyzer and keyword extraction."""

import pytest
from analyzer import SentimentAnalyzer
from schemas import RedditItem


class TestSentimentMapping:
    """Test sentiment label mapping from VADER compound scores."""

    def setup_method(self):
        """Initialize analyzer for each test."""
        self.analyzer = SentimentAnalyzer()

    def test_positive_sentiment_threshold(self):
        """Test positive sentiment at and above 0.05 threshold."""
        assert self.analyzer.get_sentiment_label(0.05) == 'positive'
        assert self.analyzer.get_sentiment_label(0.1) == 'positive'
        assert self.analyzer.get_sentiment_label(0.8) == 'positive'
        assert self.analyzer.get_sentiment_label(1.0) == 'positive'

    def test_negative_sentiment_threshold(self):
        """Test negative sentiment at and below -0.05 threshold."""
        assert self.analyzer.get_sentiment_label(-0.05) == 'negative'
        assert self.analyzer.get_sentiment_label(-0.1) == 'negative'
        assert self.analyzer.get_sentiment_label(-0.8) == 'negative'
        assert self.analyzer.get_sentiment_label(-1.0) == 'negative'

    def test_neutral_sentiment_range(self):
        """Test neutral sentiment between -0.05 and 0.05."""
        assert self.analyzer.get_sentiment_label(0.0) == 'neutral'
        assert self.analyzer.get_sentiment_label(0.04) == 'neutral'
        assert self.analyzer.get_sentiment_label(-0.04) == 'neutral'
        assert self.analyzer.get_sentiment_label(0.049) == 'neutral'
        assert self.analyzer.get_sentiment_label(-0.049) == 'neutral'

    def test_real_text_positive(self):
        """Test positive sentiment on real text."""
        post = {
            'title': 'Amazing release! Love the new features!',
            'selftext': 'Great work by the team'
        }
        label, score, _ = self.analyzer.analyze_post(post)

        assert label == 'positive'
        assert score > 0.05
        assert -1.0 <= score <= 1.0

    def test_real_text_negative(self):
        """Test negative sentiment on real text."""
        post = {
            'title': 'Terrible update. Hate the bugs and crashes.',
            'selftext': 'Very disappointed'
        }
        label, score, _ = self.analyzer.analyze_post(post)

        assert label == 'negative'
        assert score < -0.05
        assert -1.0 <= score <= 1.0

    def test_real_text_neutral(self):
        """Test neutral sentiment on real text."""
        post = {
            'title': 'Version 2.0 released',
            'selftext': 'Download available'
        }
        label, score, _ = self.analyzer.analyze_post(post)

        assert label == 'neutral'
        assert -0.05 <= score <= 0.05


class TestKeywordExtraction:
    """Test keyword extraction from titles."""

    def setup_method(self):
        """Initialize analyzer for each test."""
        self.analyzer = SentimentAnalyzer()

    def test_basic_keywords(self):
        """Test extraction of basic keywords."""
        keywords = self.analyzer.extract_keywords("Python programming tutorial")

        assert 'python' in keywords
        assert 'programming' in keywords
        assert 'tutorial' in keywords

    def test_stopwords_removed(self):
        """Test that stopwords are filtered out."""
        keywords = self.analyzer.extract_keywords(
            "The quick brown fox and the lazy dog"
        )

        # Stopwords should be removed
        assert 'the' not in keywords
        assert 'and' not in keywords

        # Content words should remain
        assert 'quick' in keywords
        assert 'brown' in keywords
        assert 'fox' in keywords

    def test_max_keywords_limit(self):
        """Test that keyword count respects limit."""
        long_text = " ".join([
            "python", "java", "javascript", "typescript", "rust",
            "golang", "ruby", "php", "swift", "kotlin", "scala"
        ])

        keywords = self.analyzer.extract_keywords(long_text, max_keywords=5)
        assert len(keywords) <= 5

    def test_keyword_frequency_sorting(self):
        """Test that keywords are sorted by frequency."""
        text = "python python python java java ruby"
        keywords = self.analyzer.extract_keywords(text)

        # Python appears most, so should be first
        assert keywords[0] == 'python'

    def test_case_insensitive(self):
        """Test that keyword extraction is case insensitive."""
        keywords = self.analyzer.extract_keywords("Python PYTHON python")

        assert len(keywords) == 1
        assert keywords[0] == 'python'

    def test_empty_text(self):
        """Test handling of empty text."""
        keywords = self.analyzer.extract_keywords("")
        assert keywords == []

    def test_short_words_filtered(self):
        """Test that very short words are filtered."""
        keywords = self.analyzer.extract_keywords("I am at it to do go python")

        # Two-letter or less words should be filtered
        assert 'i' not in keywords
        assert 'am' not in keywords
        assert 'at' not in keywords

        # Longer words should remain (if not stopwords)
        assert 'python' in keywords


class TestAggregateMath:
    """Test aggregate statistics calculations."""

    def setup_method(self):
        """Initialize analyzer for each test."""
        self.analyzer = SentimentAnalyzer()

    def test_average_sentiment_calculation(self):
        """Test average sentiment score calculation."""
        items = [
            RedditItem(
                subreddit='test', id='1', title='t1', url='u1', author='a1',
                score=10, num_comments=5, created_utc=100,
                sentiment='positive', sentiment_score=0.5, keywords=[]
            ),
            RedditItem(
                subreddit='test', id='2', title='t2', url='u2', author='a2',
                score=20, num_comments=10, created_utc=200,
                sentiment='neutral', sentiment_score=0.0, keywords=[]
            ),
            RedditItem(
                subreddit='test', id='3', title='t3', url='u3', author='a3',
                score=30, num_comments=15, created_utc=300,
                sentiment='negative', sentiment_score=-0.5, keywords=[]
            ),
        ]

        agg = self.analyzer.calculate_aggregates(items, 'test')

        assert agg.n == 3
        assert agg.average_sentiment_score == pytest.approx(0.0, abs=0.01)

    def test_standard_deviation_calculation(self):
        """Test standard deviation calculation."""
        items = [
            RedditItem(
                subreddit='python', id='1', title='t', url='u', author='a',
                score=10, num_comments=5, created_utc=100,
                sentiment='positive', sentiment_score=1.0, keywords=[]
            ),
            RedditItem(
                subreddit='python', id='2', title='t', url='u', author='a',
                score=10, num_comments=5, created_utc=100,
                sentiment='negative', sentiment_score=-1.0, keywords=[]
            ),
        ]

        agg = self.analyzer.calculate_aggregates(items, 'python')

        assert agg.n == 2
        assert agg.average_sentiment_score == pytest.approx(0.0, abs=0.01)
        assert agg.stdev > 0  # Should have non-zero standard deviation

    def test_top_keywords_aggregation(self):
        """Test top keywords aggregation across posts."""
        items = [
            RedditItem(
                subreddit='tech', id='1', title='t', url='u', author='a',
                score=10, num_comments=5, created_utc=100,
                sentiment='positive', sentiment_score=0.5,
                keywords=['python', 'programming', 'tutorial']
            ),
            RedditItem(
                subreddit='tech', id='2', title='t', url='u', author='a',
                score=20, num_comments=10, created_utc=200,
                sentiment='positive', sentiment_score=0.6,
                keywords=['python', 'django', 'web']
            ),
            RedditItem(
                subreddit='tech', id='3', title='t', url='u', author='a',
                score=30, num_comments=15, created_utc=300,
                sentiment='neutral', sentiment_score=0.0,
                keywords=['python', 'data', 'science']
            ),
        ]

        agg = self.analyzer.calculate_aggregates(items, 'tech')

        assert len(agg.top_keywords) <= 10
        # Python should be first (appears in all 3 posts)
        assert agg.top_keywords[0] == 'python'

    def test_empty_subreddit(self):
        """Test aggregates for non-existent subreddit."""
        items = [
            RedditItem(
                subreddit='python', id='1', title='t', url='u', author='a',
                score=10, num_comments=5, created_utc=100,
                sentiment='positive', sentiment_score=0.5, keywords=['python']
            ),
        ]

        agg = self.analyzer.calculate_aggregates(items, 'nonexistent')

        assert agg.n == 0
        assert agg.average_sentiment_score == 0.0
        assert agg.stdev == 0.0
        assert agg.top_keywords == []

    def test_case_insensitive_subreddit_matching(self):
        """Test that subreddit matching is case insensitive."""
        items = [
            RedditItem(
                subreddit='Python', id='1', title='t', url='u', author='a',
                score=10, num_comments=5, created_utc=100,
                sentiment='positive', sentiment_score=0.5, keywords=[]
            ),
        ]

        agg = self.analyzer.calculate_aggregates(items, 'python')
        assert agg.n == 1

        agg = self.analyzer.calculate_aggregates(items, 'PYTHON')
        assert agg.n == 1
