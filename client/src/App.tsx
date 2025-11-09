/**
 * Main App component for Reddit Topic Analyzer
 */

import { useState, useEffect } from 'react';
import InputForm from './components/InputForm';
import Aggregates from './components/Aggregates';
import ResultsTable from './components/ResultsTable';
import Toolbar from './components/Toolbar';
import { analyzeTopics, healthCheck, type AnalyzeRequest, type AnalyzeResponse } from './services/api';

export default function App() {
  const [data, setData] = useState<AnalyzeResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [openaiAvailable, setOpenaiAvailable] = useState(false);

  useEffect(() => {
    // Check backend health on mount
    healthCheck()
      .then((health) => {
        setOpenaiAvailable(health.openai_available);
      })
      .catch((err) => {
        console.error('Health check failed:', err);
      });
  }, []);

  const handleAnalyze = async (request: AnalyzeRequest) => {
    setLoading(true);
    setError(null);

    try {
      const result = await analyzeTopics(request);
      setData(result);
    } catch (err: any) {
      setError(err.message || 'Failed to analyze topics');
      console.error('Analysis error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      <header style={styles.header}>
        <h1 style={styles.title}>📊 Reddit Topic Analyzer</h1>
        <p style={styles.subtitle}>
          Analyze sentiment and topics across multiple subreddits
        </p>
        {!openaiAvailable && (
          <p style={styles.warning}>
            ⚠️ OpenAI not configured - using fallback summaries
          </p>
        )}
      </header>

      <main style={styles.main}>
        <InputForm onSubmit={handleAnalyze} loading={loading} />

        {loading && (
          <div style={styles.loading}>
            <div style={styles.spinner}></div>
            <p>Analyzing Reddit posts... This may take a moment.</p>
          </div>
        )}

        {error && (
          <div style={styles.error}>
            <strong>Error:</strong> {error}
          </div>
        )}

        {!loading && data && (
          <>
            <Toolbar data={data} />
            <Aggregates aggregates={data.aggregate} />
            <ResultsTable items={data.items} />
          </>
        )}
      </main>

      <footer style={styles.footer}>
        <p>
          Built with FastAPI, React, VADER sentiment analysis, and OpenAI
        </p>
      </footer>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    minHeight: '100vh',
    backgroundColor: '#fafafa',
  },
  header: {
    backgroundColor: 'white',
    borderBottom: '1px solid #e5e7eb',
    padding: '30px 20px',
    textAlign: 'center',
  },
  title: {
    fontSize: '36px',
    fontWeight: 'bold',
    color: '#111827',
    margin: '0 0 10px 0',
  },
  subtitle: {
    fontSize: '16px',
    color: '#6b7280',
    margin: '0',
  },
  warning: {
    fontSize: '14px',
    color: '#f59e0b',
    margin: '10px 0 0 0',
  },
  main: {
    maxWidth: '1400px',
    margin: '0 auto',
    padding: '30px 20px',
  },
  loading: {
    textAlign: 'center',
    padding: '60px 20px',
    backgroundColor: 'white',
    borderRadius: '8px',
    border: '1px solid #e5e7eb',
  },
  spinner: {
    width: '40px',
    height: '40px',
    margin: '0 auto 20px auto',
    border: '4px solid #f3f4f6',
    borderTop: '4px solid #FF4500',
    borderRadius: '50%',
    animation: 'spin 1s linear infinite',
  },
  error: {
    backgroundColor: '#fee2e2',
    border: '1px solid #f87171',
    borderRadius: '8px',
    padding: '15px 20px',
    color: '#991b1b',
    marginBottom: '20px',
  },
  footer: {
    textAlign: 'center',
    padding: '20px',
    color: '#9ca3af',
    fontSize: '14px',
  },
};
