/**
 * Input form for Reddit topic analysis
 */

import { useState } from 'react';
import type { AnalyzeRequest } from '../services/api';

interface InputFormProps {
  onSubmit: (request: AnalyzeRequest) => void;
  loading: boolean;
}

export default function InputForm({ onSubmit, loading }: InputFormProps) {
  const [subredditsText, setSubredditsText] = useState('python, programming, webdev');
  const [timeRange, setTimeRange] = useState<'day' | 'week' | 'month'>('week');
  const [limit, setLimit] = useState(20);
  const [summarize, setSummarize] = useState(true);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    // Parse subreddits from textarea (handle both CSV and newlines)
    const subreddits = subredditsText
      .split(/[,\n]/)
      .map((s) => s.trim())
      .filter((s) => s.length > 0);

    if (subreddits.length === 0) {
      alert('Please enter at least one subreddit');
      return;
    }

    if (limit < 1 || limit > 100) {
      alert('Limit must be between 1 and 100');
      return;
    }

    onSubmit({
      subreddits,
      timeRange,
      limit,
      summarize,
    });
  };

  return (
    <form onSubmit={handleSubmit} style={styles.form}>
      <div style={styles.formGroup}>
        <label style={styles.label}>
          Subreddits (comma or newline separated):
          <textarea
            value={subredditsText}
            onChange={(e) => setSubredditsText(e.target.value)}
            placeholder="python, programming, webdev"
            rows={3}
            style={styles.textarea}
            disabled={loading}
          />
        </label>
      </div>

      <div style={styles.row}>
        <div style={styles.formGroup}>
          <label style={styles.label}>
            Time Range:
            <select
              value={timeRange}
              onChange={(e) => setTimeRange(e.target.value as 'day' | 'week' | 'month')}
              style={styles.select}
              disabled={loading}
            >
              <option value="day">Past 24 Hours</option>
              <option value="week">Past Week</option>
              <option value="month">Past Month</option>
            </select>
          </label>
        </div>

        <div style={styles.formGroup}>
          <label style={styles.label}>
            Posts per Subreddit (1-100):
            <input
              type="number"
              value={limit}
              onChange={(e) => setLimit(parseInt(e.target.value) || 20)}
              min={1}
              max={100}
              style={styles.input}
              disabled={loading}
            />
          </label>
        </div>

        <div style={styles.formGroup}>
          <label style={styles.checkboxLabel}>
            <input
              type="checkbox"
              checked={summarize}
              onChange={(e) => setSummarize(e.target.checked)}
              disabled={loading}
            />
            Generate AI Summaries
          </label>
        </div>
      </div>

      <button type="submit" disabled={loading} style={styles.button}>
        {loading ? 'Analyzing...' : 'Analyze Topics'}
      </button>
    </form>
  );
}

const styles: Record<string, React.CSSProperties> = {
  form: {
    backgroundColor: '#f5f5f5',
    padding: '20px',
    borderRadius: '8px',
    marginBottom: '20px',
  },
  formGroup: {
    marginBottom: '15px',
    flex: 1,
  },
  label: {
    display: 'block',
    marginBottom: '5px',
    fontWeight: 'bold',
    fontSize: '14px',
  },
  textarea: {
    width: '100%',
    padding: '10px',
    fontSize: '14px',
    borderRadius: '4px',
    border: '1px solid #ddd',
    fontFamily: 'inherit',
    boxSizing: 'border-box',
  },
  row: {
    display: 'flex',
    gap: '15px',
    flexWrap: 'wrap',
  },
  select: {
    width: '100%',
    padding: '10px',
    fontSize: '14px',
    borderRadius: '4px',
    border: '1px solid #ddd',
    boxSizing: 'border-box',
  },
  input: {
    width: '100%',
    padding: '10px',
    fontSize: '14px',
    borderRadius: '4px',
    border: '1px solid #ddd',
    boxSizing: 'border-box',
  },
  checkboxLabel: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    fontSize: '14px',
    marginTop: '28px',
  },
  button: {
    backgroundColor: '#FF4500',
    color: 'white',
    padding: '12px 24px',
    fontSize: '16px',
    fontWeight: 'bold',
    border: 'none',
    borderRadius: '4px',
    cursor: 'pointer',
    width: '100%',
  },
};
