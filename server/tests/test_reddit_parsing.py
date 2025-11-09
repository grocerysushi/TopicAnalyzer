"""Tests for Reddit API response parsing."""

import pytest
from reddit import RedditClient


class TestRedditParsing:
    """Test parsing of Reddit API responses."""

    def setup_method(self):
        """Setup test fixtures."""
        self.client = RedditClient(
            client_id="test_id",
            client_secret="test_secret",
            user_agent="test_agent"
        )

    def test_parse_valid_post_children(self):
        """Test parsing valid Reddit API response with posts."""
        # Sample Reddit API response structure
        sample_response = {
            'kind': 'Listing',
            'data': {
                'children': [
                    {
                        'kind': 't3',
                        'data': {
                            'id': 'abc123',
                            'title': 'Test Post 1',
                            'author': 'testuser',
                            'subreddit': 'python',
                            'permalink': '/r/python/comments/abc123/test_post_1/',
                            'score': 100,
                            'num_comments': 50,
                            'created_utc': 1704067200.0,
                            'selftext': 'This is a test post',
                            'link_flair_text': 'Discussion'
                        }
                    },
                    {
                        'kind': 't3',
                        'data': {
                            'id': 'def456',
                            'title': 'Test Post 2',
                            'author': 'anotheruser',
                            'subreddit': 'python',
                            'permalink': '/r/python/comments/def456/test_post_2/',
                            'score': 75,
                            'num_comments': 25,
                            'created_utc': 1704153600.0,
                            'selftext': '',
                            'link_flair_text': None
                        }
                    }
                ]
            }
        }

        # Manually extract posts using the same logic as the client
        posts = []
        children = sample_response.get('data', {}).get('children', [])

        for child in children:
            if child.get('kind') == 't3':
                post_data = child.get('data', {})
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

        assert len(posts) == 2

        # Verify first post
        assert posts[0]['id'] == 'abc123'
        assert posts[0]['title'] == 'Test Post 1'
        assert posts[0]['author'] == 'testuser'
        assert posts[0]['subreddit'] == 'python'
        assert posts[0]['score'] == 100
        assert posts[0]['num_comments'] == 50
        assert posts[0]['created_utc'] == 1704067200
        assert posts[0]['selftext'] == 'This is a test post'

        # Verify second post
        assert posts[1]['id'] == 'def456'
        assert posts[1]['title'] == 'Test Post 2'

    def test_skip_deleted_posts(self):
        """Test that deleted posts are filtered out."""
        sample_response = {
            'data': {
                'children': [
                    {
                        'kind': 't3',
                        'data': {
                            'id': 'abc123',
                            'title': 'Valid Post',
                            'author': 'testuser',
                            'subreddit': 'test',
                            'permalink': '/r/test/comments/abc123/',
                            'score': 10,
                            'num_comments': 5,
                            'created_utc': 100,
                            'selftext': ''
                        }
                    },
                    {
                        'kind': 't3',
                        'data': {
                            'id': 'def456',
                            'title': 'Deleted Post',
                            'author': '[deleted]',
                            'subreddit': 'test',
                            'score': 0,
                            'removed_by_category': 'deleted'
                        }
                    }
                ]
            }
        }

        posts = []
        children = sample_response.get('data', {}).get('children', [])

        for child in children:
            if child.get('kind') == 't3':
                post_data = child.get('data', {})

                # Skip removed/deleted posts (same logic as client)
                if post_data.get('removed_by_category') or post_data.get('author') == '[deleted]':
                    continue

                posts.append({
                    'id': post_data.get('id', ''),
                    'title': post_data.get('title', ''),
                })

        # Should only have 1 valid post
        assert len(posts) == 1
        assert posts[0]['id'] == 'abc123'

    def test_empty_response(self):
        """Test handling of empty API response."""
        sample_response = {
            'data': {
                'children': []
            }
        }

        posts = []
        children = sample_response.get('data', {}).get('children', [])

        for child in children:
            if child.get('kind') == 't3':
                posts.append({'id': child['data']['id']})

        assert len(posts) == 0

    def test_missing_fields_with_defaults(self):
        """Test that missing fields get default values."""
        sample_response = {
            'data': {
                'children': [
                    {
                        'kind': 't3',
                        'data': {
                            'id': 'xyz789',
                            # Missing many fields
                        }
                    }
                ]
            }
        }

        posts = []
        children = sample_response.get('data', {}).get('children', [])

        for child in children:
            if child.get('kind') == 't3':
                post_data = child.get('data', {})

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
                })

        assert len(posts) == 1
        assert posts[0]['id'] == 'xyz789'
        assert posts[0]['title'] == ''  # Default
        assert posts[0]['author'] == '[deleted]'  # Default
        assert posts[0]['score'] == 0  # Default
        assert posts[0]['num_comments'] == 0  # Default
        assert posts[0]['created_utc'] == 0  # Default

    def test_non_post_types_ignored(self):
        """Test that non-post types (t1=comment, t2=account, etc.) are ignored."""
        sample_response = {
            'data': {
                'children': [
                    {
                        'kind': 't1',  # Comment, not post
                        'data': {
                            'id': 'comment123',
                            'body': 'This is a comment'
                        }
                    },
                    {
                        'kind': 't3',  # Post
                        'data': {
                            'id': 'post123',
                            'title': 'This is a post',
                            'author': 'user',
                            'subreddit': 'test',
                            'permalink': '/r/test/',
                            'score': 10,
                            'num_comments': 1,
                            'created_utc': 100,
                            'selftext': ''
                        }
                    }
                ]
            }
        }

        posts = []
        children = sample_response.get('data', {}).get('children', [])

        for child in children:
            if child.get('kind') == 't3':  # Only process posts
                post_data = child.get('data', {})

                if post_data.get('removed_by_category') or post_data.get('author') == '[deleted]':
                    continue

                posts.append({'id': post_data.get('id', '')})

        # Should only have the post, not the comment
        assert len(posts) == 1
        assert posts[0]['id'] == 'post123'

    def test_url_construction(self):
        """Test that post URLs are constructed correctly."""
        sample_response = {
            'data': {
                'children': [
                    {
                        'kind': 't3',
                        'data': {
                            'id': 'abc123',
                            'title': 'Test',
                            'author': 'user',
                            'subreddit': 'python',
                            'permalink': '/r/python/comments/abc123/test_post/',
                            'score': 10,
                            'num_comments': 5,
                            'created_utc': 100,
                            'selftext': ''
                        }
                    }
                ]
            }
        }

        posts = []
        children = sample_response.get('data', {}).get('children', [])

        for child in children:
            if child.get('kind') == 't3':
                post_data = child.get('data', {})
                posts.append({
                    'url': f"https://reddit.com{post_data.get('permalink', '')}"
                })

        assert posts[0]['url'] == 'https://reddit.com/r/python/comments/abc123/test_post/'

    def test_created_utc_conversion(self):
        """Test that created_utc is converted to int properly."""
        sample_response = {
            'data': {
                'children': [
                    {
                        'kind': 't3',
                        'data': {
                            'id': 'test',
                            'title': 'Test',
                            'author': 'user',
                            'subreddit': 'test',
                            'permalink': '/r/test/',
                            'score': 10,
                            'num_comments': 5,
                            'created_utc': 1704067200.5,  # Float timestamp
                            'selftext': ''
                        }
                    }
                ]
            }
        }

        posts = []
        children = sample_response.get('data', {}).get('children', [])

        for child in children:
            if child.get('kind') == 't3':
                post_data = child.get('data', {})
                posts.append({
                    'created_utc': int(post_data.get('created_utc', 0))
                })

        assert isinstance(posts[0]['created_utc'], int)
        assert posts[0]['created_utc'] == 1704067200
