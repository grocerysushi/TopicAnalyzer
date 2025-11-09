/**
 * Aggregate statistics display per subreddit
 */

import type { SubredditAggregate } from '../services/api';

interface AggregatesProps {
  aggregates: Record<string, SubredditAggregate>;
}

export default function Aggregates({ aggregates }: AggregatesProps) {
  const subreddits = Object.keys(aggregates).sort();

  if (subreddits.length === 0) {
    return null;
  }

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Subreddit Aggregates</h2>

      <div style={styles.grid}>
        {subreddits.map((subreddit) => {
          const agg = aggregates[subreddit];
          return (
            <div key={subreddit} style={styles.card}>
              <h3 style={styles.subreddit}>r/{subreddit}</h3>

              <div style={styles.stats}>
                <div style={styles.stat}>
                  <span style={styles.statLabel}>Posts:</span>
                  <span style={styles.statValue}>{agg.n}</span>
                </div>

                <div style={styles.stat}>
                  <span style={styles.statLabel}>Avg Sentiment:</span>
                  <span
                    style={{
                      ...styles.statValue,
                      color: getSentimentColor(agg.average_sentiment_score),
                    }}
                  >
                    {agg.average_sentiment_score.toFixed(3)}
                  </span>
                </div>

                <div style={styles.stat}>
                  <span style={styles.statLabel}>Std Dev:</span>
                  <span style={styles.statValue}>{agg.stdev.toFixed(3)}</span>
                </div>
              </div>

              <div style={styles.keywords}>
                <strong style={styles.keywordsTitle}>Top Keywords:</strong>
                <div style={styles.keywordTags}>
                  {agg.top_keywords.slice(0, 8).map((keyword) => (
                    <span key={keyword} style={styles.keywordTag}>
                      {keyword}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function getSentimentColor(score: number): string {
  if (score >= 0.05) return '#22c55e'; // Green
  if (score <= -0.05) return '#ef4444'; // Red
  return '#6b7280'; // Gray
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    marginBottom: '30px',
  },
  title: {
    fontSize: '24px',
    marginBottom: '15px',
    color: '#333',
  },
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))',
    gap: '20px',
  },
  card: {
    backgroundColor: 'white',
    border: '1px solid #e5e7eb',
    borderRadius: '8px',
    padding: '20px',
    boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
  },
  subreddit: {
    fontSize: '18px',
    fontWeight: 'bold',
    marginBottom: '15px',
    color: '#FF4500',
  },
  stats: {
    marginBottom: '15px',
  },
  stat: {
    display: 'flex',
    justifyContent: 'space-between',
    marginBottom: '8px',
    fontSize: '14px',
  },
  statLabel: {
    color: '#6b7280',
  },
  statValue: {
    fontWeight: 'bold',
    color: '#111827',
  },
  keywords: {
    marginTop: '15px',
  },
  keywordsTitle: {
    display: 'block',
    fontSize: '14px',
    marginBottom: '8px',
    color: '#374151',
  },
  keywordTags: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '6px',
  },
  keywordTag: {
    backgroundColor: '#f3f4f6',
    padding: '4px 10px',
    borderRadius: '12px',
    fontSize: '12px',
    color: '#4b5563',
  },
};
