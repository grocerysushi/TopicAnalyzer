# Quick Start Guide - Reddit Topic Analyzer

## 🚀 Fastest Way to Run (Docker)

### Prerequisites
- Docker Desktop installed and running

### Steps

1. **Navigate to project directory**
```bash
cd reddit-topic-analyzer
```

2. **Configure Reddit API credentials**
```bash
cd server
cp .env.example .env
```

Edit `server/.env` and add your credentials:
```env
REDDIT_CLIENT_ID=your_reddit_client_id_here
REDDIT_CLIENT_SECRET=your_reddit_client_secret_here
REDDIT_USER_AGENT=TopicAnalyzer/1.0 (by u/your_reddit_username)
OPENAI_API_KEY=your_openai_api_key_here  # Optional
```

3. **Start the application**
```bash
cd ..  # Back to project root
docker-compose up -d
```

4. **Access the app**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000/docs

5. **Test it**
- Enter subreddits: `python, programming`
- Click "Analyze Topics"
- View results, aggregates, and export data!

## 🛠️ Local Development Setup

### Backend

```bash
cd server

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (macOS/Linux)
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure .env (see above)
cp .env.example .env
# Edit .env with your credentials

# Run server
uvicorn app:app --reload --port 8000
```

Backend running at: http://localhost:8000

### Frontend

**Open new terminal**

```bash
cd client

# Install dependencies
npm install

# Run dev server
npm run dev
```

Frontend running at: http://localhost:5173

## 🧪 Running Tests

### Backend Tests

```bash
cd server
source venv/bin/activate  # or venv\Scripts\activate on Windows
pytest tests/ -v
```

Expected output:
```
test_analyzer.py::TestSentimentMapping::test_positive_sentiment_threshold PASSED
test_analyzer.py::TestSentimentMapping::test_negative_sentiment_threshold PASSED
test_analyzer.py::TestKeywordExtraction::test_basic_keywords PASSED
test_analyzer.py::TestAggregateMath::test_average_sentiment_calculation PASSED
test_reddit_parsing.py::TestRedditParsing::test_parse_valid_post_children PASSED
...
```

### Test with Coverage

```bash
pytest tests/ -v --cov=. --cov-report=html
```

Open `htmlcov/index.html` to view coverage report.

## 📊 Example API Test

### Using the Swagger UI

1. Go to http://localhost:8000/docs
2. Click on `POST /api/analyze`
3. Click "Try it out"
4. Use this request body:

```json
{
  "subreddits": ["technology", "movies"],
  "timeRange": "week",
  "limit": 5,
  "summarize": true
}
```

5. Click "Execute"

Expected response:
- 5-10 items (Reddit may return fewer)
- Each item has: sentiment, score, keywords, summary
- Aggregate stats for each subreddit

### Using curl

```bash
curl -X POST "http://localhost:8000/api/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "subreddits": ["technology"],
    "timeRange": "week",
    "limit": 5,
    "summarize": true
  }'
```

## 🎯 Acceptance Criteria Verification

### ✅ Test 1: Multiple Subreddits
```json
{
  "subreddits": ["technology", "movies"],
  "timeRange": "week",
  "limit": 5,
  "summarize": true
}
```

**Expected:**
- Returns 5-10 items total
- Aggregate has entries for both "technology" and "movies"
- Each item has all required fields

### ✅ Test 2: Invalid Subreddit Handling
```json
{
  "subreddits": ["validsubreddit", "invalidsubreddit12345xyz"],
  "timeRange": "week",
  "limit": 5,
  "summarize": true
}
```

**Expected:**
- Server returns 200 (not 500)
- Still returns data for valid subreddit
- Invalid subreddit is skipped (logged)

### ✅ Test 3: Without OpenAI
Remove `OPENAI_API_KEY` from `.env` and restart:

**Expected:**
- Summaries still present (fallback = truncated title)
- Response is fast
- No errors

### ✅ Test 4: CORS
Open browser console on http://localhost:5173:

**Expected:**
- No CORS errors
- API requests succeed
- Data displays correctly

### ✅ Test 5: CSV Export
1. Run analysis with 10+ posts
2. Click "Export CSV" button
3. Open downloaded file

**Expected:**
- CSV has all columns: Subreddit, Title, URL, Score, Comments, Sentiment, etc.
- Data is properly formatted
- Quotes are escaped

### ✅ Test 6: JSON Export
1. Click "Export JSON" button
2. Open downloaded file

**Expected:**
- Valid JSON structure
- Contains `items` array and `aggregate` object
- Matches API response format

## 🔍 Troubleshooting

### Issue: Backend won't start

**Check:**
```bash
cd server
cat .env  # Verify credentials are set
python --version  # Should be 3.11+
pip list | grep fastapi  # Verify packages installed
```

### Issue: Frontend shows "Failed to fetch"

**Check:**
```bash
# Is backend running?
curl http://localhost:8000/api/health

# Expected: {"ok":true,"openai_available":true}
```

### Issue: No results returned

**Check:**
- Are subreddit names correct? (no `r/` prefix)
- Try larger time range (month instead of day)
- Try more popular subreddits (python, programming, technology)

### Issue: Rate limit error (429)

**Solution:**
- Wait 60 seconds
- Reduce number of subreddits
- Reduce posts per subreddit

## 📁 Project Structure

```
reddit-topic-analyzer/
├── server/                     # FastAPI backend
│   ├── app.py                 # Main application
│   ├── config.py              # Settings management
│   ├── reddit.py              # Reddit OAuth client
│   ├── analyzer.py            # Sentiment & keywords
│   ├── summarizer.py          # OpenAI integration
│   ├── schemas.py             # Pydantic models
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile            # Backend container
│   ├── .env.example          # Template for credentials
│   └── tests/                # pytest tests
│       ├── test_analyzer.py
│       └── test_reddit_parsing.py
│
├── client/                    # React frontend
│   ├── src/
│   │   ├── App.tsx           # Main component
│   │   ├── services/api.ts   # API client
│   │   └── components/       # UI components
│   │       ├── InputForm.tsx
│   │       ├── ResultsTable.tsx
│   │       ├── Aggregates.tsx
│   │       └── Toolbar.tsx
│   ├── package.json          # Node dependencies
│   ├── vite.config.ts        # Vite configuration
│   ├── Dockerfile           # Frontend container
│   └── .env.example         # Template
│
├── docker-compose.yml        # Orchestration
├── README.md                 # Project overview
├── SETUP_GUIDE.md           # Detailed setup guide
└── RUN_INSTRUCTIONS.md      # This file
```

## 🎓 How It Works

1. **User Input** → Frontend collects subreddits, time range, limit, options

2. **API Request** → POST to `/api/analyze` with parameters

3. **Reddit OAuth** → Backend authenticates with Reddit API

4. **Fetch Posts** → Get top posts from each subreddit

5. **Sentiment Analysis** → VADER analyzes each post title

6. **Keyword Extraction** → Tokenize, filter stopwords, count frequency

7. **Summarization** → OpenAI (or fallback) generates summaries

8. **Aggregation** → Calculate stats per subreddit (avg, stdev, keywords)

9. **Response** → Return items + aggregates to frontend

10. **Display** → Show tables, charts, export options

## 🚢 Deployment

For production deployment, see the main `README.md`.

Quick tips:
- Use environment-specific `.env` files
- Set `ALLOW_ORIGINS` to your frontend domain
- Use production-grade WSGI server (gunicorn)
- Build frontend: `npm run build`
- Serve `client/dist/` with nginx or CDN

## ✅ Success Checklist

Before running, verify:

- [ ] Docker installed (for Docker method)
- [ ] Python 3.11+ installed (for local method)
- [ ] Node.js 18+ installed (for local method)
- [ ] Reddit API credentials obtained
- [ ] `.env` file created in `server/`
- [ ] Credentials added to `.env`

After running, verify:

- [ ] Backend health check: http://localhost:8000/api/health returns `{"ok":true}`
- [ ] Frontend loads: http://localhost:5173 shows UI
- [ ] Can submit analysis request
- [ ] Results display correctly
- [ ] Aggregates panel shows stats
- [ ] Export CSV works
- [ ] Export JSON works
- [ ] Tests pass: `pytest tests/ -v`

## 🎉 You're Ready!

The application is now running. Try analyzing these popular subreddits:

- Technology: `technology, programming, machinelearning`
- Entertainment: `movies, television, gaming`
- Science: `science, askscience, space`
- News: `worldnews, news, politics`

Happy analyzing! 📊
