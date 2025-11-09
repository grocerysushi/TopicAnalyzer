# Reddit Topic Analyzer - Complete Setup Guide

This guide provides step-by-step instructions for setting up and running the Reddit Topic Analyzer application.

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Getting Reddit API Credentials](#getting-reddit-api-credentials)
3. [Getting OpenAI API Key (Optional)](#getting-openai-api-key-optional)
4. [Setup Method 1: Docker (Recommended)](#setup-method-1-docker-recommended)
5. [Setup Method 2: Local Development](#setup-method-2-local-development)
6. [Testing the Application](#testing-the-application)
7. [Running Tests](#running-tests)
8. [Troubleshooting](#troubleshooting)

## Prerequisites

### For Docker Setup
- Docker Desktop installed ([Download](https://www.docker.com/products/docker-desktop))
- Docker Compose (included with Docker Desktop)

### For Local Setup
- Python 3.11+ ([Download](https://www.python.org/downloads/))
- Node.js 18+ ([Download](https://nodejs.org/))
- npm (comes with Node.js)

## Getting Reddit API Credentials

**Required** - The application needs these to fetch Reddit data.

1. Go to [https://www.reddit.com/prefs/apps](https://www.reddit.com/prefs/apps)

2. Scroll down and click **"create another app..."**

3. Fill in the form:
   - **name**: `Reddit Topic Analyzer` (or any name)
   - **App type**: Select **"script"**
   - **description**: `Analyze Reddit topics` (optional)
   - **about url**: (leave blank)
   - **redirect uri**: `http://localhost:8000`

4. Click **"create app"**

5. Copy your credentials:
   - **Client ID**: The string under "personal use script" (e.g., `ESpMDPjkrPUuqcYzAJP40g`)
   - **Client Secret**: The longer string labeled "secret" (e.g., `0ybgegTWhkemfpNhMLD5klAvmF0IIQ`)

6. Save these values - you'll need them in the next step!

## Getting OpenAI API Key (Optional)

**Optional** - Only needed if you want AI-powered summaries. Without it, summaries will be truncated titles.

1. Go to [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)

2. Sign up or log in

3. Click **"Create new secret key"**

4. Copy the key (starts with `sk-...`) - you won't be able to see it again!

5. Note: You'll need to add credits to your OpenAI account to use the API

## Setup Method 1: Docker (Recommended)

### Step 1: Create Environment File

```bash
cd reddit-topic-analyzer/server
cp .env.example .env
```

Edit `server/.env` and add your credentials:

```env
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
REDDIT_USER_AGENT=TopicAnalyzer/1.0 (by u/your_reddit_username)
OPENAI_API_KEY=your_openai_key_here  # Optional
```

### Step 2: Start the Application

```bash
# From the project root directory
docker-compose up -d
```

This will:
- Build both backend and frontend containers
- Start the backend on http://localhost:8000
- Start the frontend on http://localhost:5173

### Step 3: Access the Application

Open your browser and go to:
- **Frontend**: http://localhost:5173
- **Backend API Docs**: http://localhost:8000/docs

### Step 4: Stop the Application

```bash
docker-compose down
```

## Setup Method 2: Local Development

### Backend Setup

```bash
# Navigate to server directory
cd server

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add your credentials (see above)

# Run the server
uvicorn app:app --reload --port 8000
```

The backend will be available at http://localhost:8000

### Frontend Setup

Open a **new terminal window**:

```bash
# Navigate to client directory
cd client

# Install dependencies
npm install

# Create .env file
cp .env.example .env
# (Default VITE_API_URL=http://localhost:8000 should work)

# Run the development server
npm run dev
```

The frontend will be available at http://localhost:5173

## Testing the Application

### 1. Open the Frontend

Go to http://localhost:5173

### 2. Submit a Test Query

Try these example inputs:

**Subreddits:**
```
python, programming, webdev
```

**Settings:**
- Time Range: Past Week
- Posts per Subreddit: 10
- Generate AI Summaries: ✓ (checked)

### 3. Click "Analyze Topics"

The app will:
- Fetch top posts from each subreddit
- Analyze sentiment using VADER
- Extract keywords
- Generate summaries (AI or fallback)
- Display results in a table
- Show aggregate statistics per subreddit

### 4. Export Results

Use the toolbar buttons to:
- **Export CSV**: Download data as spreadsheet
- **Export JSON**: Download raw JSON data

## Running Tests

### Backend Tests

```bash
cd server

# Activate virtual environment (if not already active)
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=. --cov-report=html

# View coverage report
# Windows: start htmlcov/index.html
# macOS: open htmlcov/index.html
```

### Test Coverage

The tests cover:
- ✅ Sentiment mapping (positive/negative/neutral thresholds)
- ✅ Keyword extraction and stopword filtering
- ✅ Aggregate statistics (average, std dev, top keywords)
- ✅ Reddit API response parsing
- ✅ Edge cases (empty data, missing fields, deleted posts)

## Troubleshooting

### Backend Issues

**Problem**: `401 Unauthorized` error

**Solution**: Check your Reddit credentials in `server/.env`:
- Make sure `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` are correct
- Verify the user agent format

---

**Problem**: `ModuleNotFoundError: No module named 'vaderSentiment'`

**Solution**: Reinstall VADER:
```bash
pip install --force-reinstall vaderSentiment
```

---

**Problem**: OpenAI not working

**Solution**:
- Verify your API key in `server/.env`
- Check you have credits at https://platform.openai.com/account/billing
- The app will work without OpenAI (using fallback summaries)

### Frontend Issues

**Problem**: `Failed to fetch` error

**Solution**:
- Make sure the backend is running on http://localhost:8000
- Check `client/.env` has correct `VITE_API_URL`
- Verify CORS is enabled in backend (it should be by default)

---

**Problem**: `npm install` fails

**Solution**:
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and try again
rm -rf node_modules
npm install
```

### Docker Issues

**Problem**: Port already in use

**Solution**:
```bash
# Check what's using the port
# Windows:
netstat -ano | findstr :8000
# macOS/Linux:
lsof -i :8000

# Change the port in docker-compose.yml or stop the conflicting service
```

---

**Problem**: Container fails to start

**Solution**:
```bash
# View logs
docker-compose logs backend
docker-compose logs frontend

# Rebuild containers
docker-compose down
docker-compose up --build
```

### API Rate Limiting

**Problem**: Reddit API rate limit (429 error)

**Solution**:
- Reddit allows about 60 requests per minute
- Reduce the number of subreddits or posts per query
- Wait a minute before retrying

### Data Issues

**Problem**: No posts returned

**Solution**:
- Try different subreddits (some may be private)
- Change time range (some subreddits have low activity)
- Verify subreddit names are correct (without r/ prefix)

## Configuration Reference

### Backend Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `REDDIT_CLIENT_ID` | Yes | - | Reddit OAuth client ID |
| `REDDIT_CLIENT_SECRET` | Yes | - | Reddit OAuth secret |
| `REDDIT_USER_AGENT` | No | TopicAnalyzer/1.0 | User agent string |
| `OPENAI_API_KEY` | No | - | OpenAI API key for summaries |
| `PORT` | No | 8000 | Backend server port |
| `ALLOW_ORIGINS` | No | http://localhost:5173 | CORS allowed origins |

### Frontend Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `VITE_API_URL` | No | http://localhost:8000 | Backend API URL |

## Next Steps

1. **Customize Analysis**:
   - Try different subreddit combinations
   - Experiment with time ranges
   - Compare sentiment across communities

2. **Extend Functionality**:
   - Modify `server/analyzer.py` to customize sentiment analysis
   - Update `client/src/components/` to change UI
   - Add new API endpoints in `server/app.py`

3. **Deploy to Production**:
   - See `README.md` for deployment instructions
   - Consider using services like Heroku, Railway, or DigitalOcean
   - Don't forget to update CORS settings for production

## Support

If you encounter issues not covered here:

1. Check the logs:
   - Backend: Console where uvicorn is running
   - Frontend: Browser console (F12)
   - Docker: `docker-compose logs`

2. Verify API responses:
   - Go to http://localhost:8000/docs
   - Test the `/api/health` and `/api/analyze` endpoints directly

3. Review the code:
   - Backend: `server/app.py`, `server/reddit.py`
   - Frontend: `client/src/App.tsx`, `client/src/services/api.ts`

## Success Checklist

✅ Reddit API credentials obtained and configured
✅ Backend starts without errors on port 8000
✅ Frontend starts without errors on port 5173
✅ Health check shows `ok: true` at http://localhost:8000/api/health
✅ Can submit analysis request and see results
✅ Aggregates panel shows statistics per subreddit
✅ Results table displays posts with sentiment and keywords
✅ Export CSV and JSON buttons work
✅ Backend tests pass with `pytest tests/ -v`

Congratulations! Your Reddit Topic Analyzer is fully set up and working! 🎉
