/**
 * Results table displaying analyzed Reddit posts
 */

import type { RedditItem } from '../services/api';

interface ResultsTableProps {
  items: RedditItem[];
}

export default function ResultsTable({ items }: ResultsTableProps) {
  if (items.length === 0) {
    return (
      <div style={styles.empty}>
        <p>No results yet. Submit a query to analyze Reddit topics.</p>
      </div>
    );
  }

  return (
    <div style={styles.container}>
      <div style={styles.tableWrapper}>
        <table style={styles.table}>
          <thead>
            <tr>
              <th style={styles.th}>Subreddit</th>
              <th style={styles.th}>Title</th>
              <th style={styles.th}>Score</th>
              <th style={styles.th}>Comments</th>
              <th style={styles.th}>Sentiment</th>
              <th style={styles.th}>Score</th>
              <th style={styles.th}>Summary</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id} style={styles.tr}>
                <td style={styles.td}>
                  <span style={styles.subreddit}>r/{item.subreddit}</span>
                </td>
                <td style={styles.td}>
                  <a
                    href={item.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    style={styles.link}
                  >
                    {item.title}
                  </a>
                  <div style={styles.keywords}>
                    {item.keywords.slice(0, 5).map((keyword) => (
                      <span key={keyword} style={styles.keywordTag}>
                        {keyword}
                      </span>
                    ))}
                  </div>
                </td>
                <td style={styles.td}>{item.score.toLocaleString()}</td>
                <td style={styles.td}>{item.num_comments.toLocaleString()}</td>
                <td style={styles.td}>
                  <span style={getSentimentStyle(item.sentiment)}>{item.sentiment}</span>
                </td>
                <td style={styles.td}>
                  <span style={{ color: getSentimentColor(item.sentiment_score) }}>
                    {item.sentiment_score.toFixed(3)}
                  </span>
                </td>
                <td style={styles.td}>
                  <span style={styles.summary}>{item.summary || '—'}</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function getSentimentStyle(sentiment: string): React.CSSProperties {
  const baseStyle = {
    padding: '4px 12px',
    borderRadius: '12px',
    fontSize: '12px',
    fontWeight: 'bold',
  };

  if (sentiment === 'positive') {
    return { ...baseStyle, backgroundColor: '#dcfce7', color: '#166534' };
  } else if (sentiment === 'negative') {
    return { ...baseStyle, backgroundColor: '#fee2e2', color: '#991b1b' };
  } else {
    return { ...baseStyle, backgroundColor: '#f3f4f6', color: '#4b5563' };
  }
}

function getSentimentColor(score: number): string {
  if (score >= 0.05) return '#22c55e';
  if (score <= -0.05) return '#ef4444';
  return '#6b7280';
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    marginTop: '20px',
  },
  tableWrapper: {
    overflowX: 'auto',
    backgroundColor: 'white',
    borderRadius: '8px',
    border: '1px solid #e5e7eb',
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse',
    fontSize: '14px',
  },
  th: {
    backgroundColor: '#f9fafb',
    padding: '12px',
    textAlign: 'left',
    fontWeight: 'bold',
    color: '#374151',
    borderBottom: '2px solid #e5e7eb',
    position: 'sticky',
    top: 0,
  },
  tr: {
    borderBottom: '1px solid #f3f4f6',
  },
  td: {
    padding: '12px',
    verticalAlign: 'top',
  },
  subreddit: {
    color: '#FF4500',
    fontWeight: 'bold',
    fontSize: '13px',
  },
  link: {
    color: '#2563eb',
    textDecoration: 'none',
    fontWeight: '500',
    display: 'block',
    marginBottom: '6px',
  },
  keywords: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '4px',
    marginTop: '4px',
  },
  keywordTag: {
    backgroundColor: '#f3f4f6',
    padding: '2px 8px',
    borderRadius: '8px',
    fontSize: '11px',
    color: '#6b7280',
  },
  summary: {
    fontSize: '13px',
    color: '#6b7280',
    fontStyle: 'italic',
    display: 'block',
    maxWidth: '300px',
  },
  empty: {
    textAlign: 'center',
    padding: '60px 20px',
    backgroundColor: '#f9fafb',
    borderRadius: '8px',
    color: '#6b7280',
  },
};
