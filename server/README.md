# Reddit Topic Analyzer - Backend

FastAPI backend for analyzing Reddit threads with sentiment analysis and AI summarization.

## Features

- Reddit OAuth 2.0 authentication
- Async HTTP client with httpx
- VADER sentiment analysis
- Optional OpenAI summarization
- Full test coverage
- Production-ready error handling

## Prerequisites

- Python 3.11+
- Reddit API credentials
- OpenAI API key (optional)

## Getting Reddit API Credentials

1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" or "Create Another App"
3. Fill in the form:
   - **name**: Reddit Topic Analyzer
   - **type**: Select "script"
   - **description**: Analyze Reddit threads
   - **about url**: (leave blank)
   - **redirect uri**: http://localhost:8000
4. Click "Create app"
5. Copy the **client ID** (under the app name) and **client secret**

## Setup

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your credentials
# REDDIT_CLIENT_ID=your_client_id
# REDDIT_CLIENT_SECRET=your_secret
# REDDIT_USER_AGENT=TopicAnalyzer/1.0 (by u/yourusername)
# OPENAI_API_KEY=your_key (optional)
```

## Running

### Development
```bash
uvicorn app:app --reload --port 8000
```

### Production
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=. --cov-report=html

# View coverage report
open htmlcov/index.html  # macOS
start htmlcov/index.html  # Windows
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Health Check
```
GET /api/health
```

Response:
```json
{
  "ok": true,
  "openai_available": false
}
```

### Analyze Thread
```
POST /api/analyze
Content-Type: application/json

{
  "url": "https://www.reddit.com/r/programming/comments/...",
  "use_openai": false
}
```

Response: See main README for full response schema.

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `REDDIT_CLIENT_ID` | Yes | - | Reddit API client ID |
| `REDDIT_CLIENT_SECRET` | Yes | - | Reddit API client secret |
| `REDDIT_USER_AGENT` | No | TopicAnalyzer/1.0 | User agent string |
| `OPENAI_API_KEY` | No | - | OpenAI API key for summarization |
| `PORT` | No | 8000 | Server port |
| `ALLOW_ORIGINS` | No | http://localhost:5173 | CORS allowed origins |

## Project Structure

```
server/
├── app.py              # FastAPI application
├── config.py           # Configuration management
├── reddit.py           # Reddit OAuth client
├── analyzer.py         # VADER sentiment analysis
├── summarizer.py       # OpenAI summarization
├── schemas.py          # Pydantic models
├── requirements.txt    # Python dependencies
├── .env.example        # Environment template
└── tests/
    ├── test_analyzer.py
    └── test_reddit_parsing.py
```

## Error Handling

The API returns structured error responses:

```json
{
  "detail": "Error message",
  "status_code": 400
}
```

Common errors:
- `400`: Invalid URL or request
- `401`: Reddit authentication failed
- `404`: Thread not found
- `500`: Internal server error

## Development

### Code Style
```bash
# Format code
black .

# Lint
flake8 .

# Type checking
mypy .
```

## Troubleshooting

**Reddit API 401 Unauthorized**
- Check your client ID and secret
- Ensure credentials are in `.env` file
- Verify user agent string

**VADER import error**
- Run: `pip install vaderSentiment`
- May need to reinstall: `pip install --force-reinstall vaderSentiment`

**OpenAI not working**
- Verify API key is valid
- Check you have credits in your account
- Ensure `OPENAI_API_KEY` is in `.env`
