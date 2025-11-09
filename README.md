# Reddit Topic Analyzer

A production-ready web application that analyzes Reddit threads using sentiment analysis and AI-powered summarization.

## Features

- Fetch and parse Reddit threads via JSON API
- VADER sentiment analysis on comments
- Optional OpenAI-powered summarization
- Export results to CSV/JSON
- Production-ready Docker deployment
- Full TypeScript frontend with React
- Comprehensive test coverage

## Tech Stack

### Backend
- FastAPI (async Python web framework)
- httpx (async HTTP client for Reddit API)
- VADER (sentiment analysis)
- OpenAI API (optional, for summarization)
- pytest (testing)

### Frontend
- React 18
- TypeScript
- Vite (build tool)
- Modern UI with data tables and visualizations

## Quick Start with Docker

```bash
# Clone and navigate to the project
cd reddit-topic-analyzer

# Start both services
docker-compose up -d

# Access the application
# Frontend: http://localhost:5173
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Development Setup

### Prerequisites
- Python 3.9+
- Node.js 18+
- npm or yarn

### Backend Setup

```bash
cd server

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
# Edit .env and add your OpenAI API key if using summarization

# Run the server
uvicorn app:app --reload --port 8000

# Run tests
pytest tests/ -v
```

### Frontend Setup

```bash
cd client

# Install dependencies
npm install

# Create .env file
cp .env.example .env

# Run development server
npm run dev

# Build for production
npm run build

# Run production preview
npm run preview
```

## API Documentation

Once the backend is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Main Endpoint

**POST** `/analyze`

Request body:
```json
{
  "url": "https://www.reddit.com/r/programming/comments/...",
  "use_openai": false
}
```

Response:
```json
{
  "thread_title": "...",
  "subreddit": "...",
  "author": "...",
  "comments": [
    {
      "author": "...",
      "body": "...",
      "score": 42,
      "sentiment": {
        "compound": 0.5,
        "positive": 0.3,
        "neutral": 0.6,
        "negative": 0.1,
        "label": "positive"
      }
    }
  ],
  "aggregates": {
    "total_comments": 100,
    "avg_sentiment": 0.25,
    "positive_count": 60,
    "neutral_count": 30,
    "negative_count": 10,
    "avg_score": 15.5
  },
  "summary": "Optional AI-generated summary..."
}
```

## Testing

### Backend Tests
```bash
cd server
pytest tests/ -v --cov=. --cov-report=html
```

### Test Coverage
- Reddit API parsing
- Sentiment analysis accuracy
- Error handling
- Edge cases

## Environment Variables

### Backend (.env)
```
OPENAI_API_KEY=your_openai_api_key_here  # Optional
```

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000
```

## Production Deployment

### Using Docker Compose
```bash
docker-compose up -d --build
```

### Manual Deployment

**Backend:**
```bash
cd server
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd client
npm install
npm run build
# Serve the dist/ folder with nginx or similar
```

## Project Structure

```
reddit-topic-analyzer/
├── server/                 # FastAPI backend
│   ├── app.py             # Main FastAPI application
│   ├── reddit.py          # Reddit API client
│   ├── analyzer.py        # VADER sentiment analysis
│   ├── summarizer.py      # OpenAI summarization
│   ├── schemas.py         # Pydantic models
│   ├── requirements.txt   # Python dependencies
│   ├── .env.example       # Environment template
│   └── tests/            # Backend tests
├── client/                # React frontend
│   ├── src/
│   │   ├── App.tsx       # Main app component
│   │   ├── services/api.ts  # API client
│   │   └── components/   # React components
│   ├── package.json      # Node dependencies
│   └── vite.config.ts    # Vite configuration
├── docker-compose.yml    # Docker orchestration
└── README.md            # This file
```

## License

MIT

## Contributing

Pull requests are welcome! Please ensure tests pass before submitting.
