/**
 * Toolbar with export buttons
 */

import { downloadCSV, downloadJSON, type AnalyzeResponse } from '../services/api';

interface ToolbarProps {
  data: AnalyzeResponse | null;
}

export default function Toolbar({ data }: ToolbarProps) {
  if (!data || data.items.length === 0) {
    return null;
  }

  const handleExportCSV = () => {
    downloadCSV(data.items);
  };

  const handleExportJSON = () => {
    downloadJSON(data);
  };

  return (
    <div style={styles.toolbar}>
      <div style={styles.info}>
        <strong>{data.items.length}</strong> posts analyzed across{' '}
        <strong>{Object.keys(data.aggregate).length}</strong> subreddits
      </div>

      <div style={styles.buttons}>
        <button onClick={handleExportCSV} style={styles.button}>
          📊 Export CSV
        </button>
        <button onClick={handleExportJSON} style={styles.button}>
          📁 Export JSON
        </button>
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  toolbar: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '15px 20px',
    backgroundColor: 'white',
    borderRadius: '8px',
    marginBottom: '15px',
    border: '1px solid #e5e7eb',
    flexWrap: 'wrap',
    gap: '10px',
  },
  info: {
    fontSize: '14px',
    color: '#374151',
  },
  buttons: {
    display: 'flex',
    gap: '10px',
  },
  button: {
    backgroundColor: '#f3f4f6',
    border: '1px solid #d1d5db',
    padding: '8px 16px',
    borderRadius: '6px',
    fontSize: '14px',
    fontWeight: '500',
    cursor: 'pointer',
    transition: 'background-color 0.2s',
  },
};
