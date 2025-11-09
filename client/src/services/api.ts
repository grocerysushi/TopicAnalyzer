/**
 * API client for Reddit Topic Analyzer backend
 */

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface RedditItem {
  subreddit: string;
  id: string;
  title: string;
  url: string;
  author: string;
  score: number;
  num_comments: number;
  created_utc: number;
  summary?: string;
  sentiment: 'positive' | 'neutral' | 'negative';
  sentiment_score: number;
  keywords: string[];
}

export interface SubredditAggregate {
  average_sentiment_score: number;
  stdev: number;
  n: number;
  top_keywords: string[];
}

export interface AnalyzeRequest {
  subreddits: string[];
  timeRange: 'day' | 'week' | 'month';
  limit: number;
  summarize: boolean;
}

export interface AnalyzeResponse {
  items: RedditItem[];
  aggregate: Record<string, SubredditAggregate>;
}

export interface HealthResponse {
  ok: boolean;
  openai_available: boolean;
}

export class APIError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = 'APIError';
  }
}

/**
 * Check backend health
 */
export async function healthCheck(): Promise<HealthResponse> {
  const response = await fetch(`${API_URL}/api/health`);

  if (!response.ok) {
    throw new APIError(response.status, 'Health check failed');
  }

  return response.json();
}

/**
 * Analyze topics across subreddits
 */
export async function analyzeTopics(request: AnalyzeRequest): Promise<AnalyzeResponse> {
  const response = await fetch(`${API_URL}/api/analyze`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new APIError(response.status, errorData.detail || 'Analysis failed');
  }

  return response.json();
}

/**
 * Export data to CSV format
 */
export function exportToCSV(items: RedditItem[]): string {
  if (items.length === 0) return '';

  // CSV header
  const headers = [
    'Subreddit',
    'Title',
    'URL',
    'Author',
    'Score',
    'Comments',
    'Sentiment',
    'Sentiment Score',
    'Keywords',
    'Summary',
  ];

  // CSV rows
  const rows = items.map((item) => [
    item.subreddit,
    `"${item.title.replace(/"/g, '""')}"`, // Escape quotes
    item.url,
    item.author,
    item.score.toString(),
    item.num_comments.toString(),
    item.sentiment,
    item.sentiment_score.toFixed(4),
    `"${item.keywords.join(', ')}"`,
    item.summary ? `"${item.summary.replace(/"/g, '""')}"` : '',
  ]);

  // Combine header and rows
  const csv = [headers.join(','), ...rows.map((row) => row.join(','))].join('\n');

  return csv;
}

/**
 * Download CSV file
 */
export function downloadCSV(items: RedditItem[], filename = 'reddit-analysis.csv'): void {
  const csv = exportToCSV(items);
  const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');
  const url = URL.createObjectURL(blob);

  link.setAttribute('href', url);
  link.setAttribute('download', filename);
  link.style.visibility = 'hidden';

  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

/**
 * Download JSON file
 */
export function downloadJSON(data: AnalyzeResponse, filename = 'reddit-analysis.json'): void {
  const json = JSON.stringify(data, null, 2);
  const blob = new Blob([json], { type: 'application/json;charset=utf-8;' });
  const link = document.createElement('a');
  const url = URL.createObjectURL(blob);

  link.setAttribute('href', url);
  link.setAttribute('download', filename);
  link.style.visibility = 'hidden';

  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}
