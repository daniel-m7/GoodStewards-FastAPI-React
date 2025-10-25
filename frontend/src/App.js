import React, { useState, useEffect } from 'react';
import axios from 'axios';
import FileUpload from './components/FileUpload';
import ReceiptTable from './components/ReceiptTable';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [receipts, setReceipts] = useState([]);
  const [loading, setLoading] = useState(false);
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState(null);

  // Fetch receipts on component mount
  useEffect(() => {
    fetchReceipts();
    fetchSummary();
  }, []);

  const fetchReceipts = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/receipts`);
      setReceipts(response.data);
      setError(null);
    } catch (error) {
      console.error('Error fetching receipts:', error);
      setError('Failed to load receipts. Make sure the backend is running.');
    }
  };

  const fetchSummary = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/receipts/summary/stats`);
      setSummary(response.data);
    } catch (error) {
      console.error('Error fetching summary:', error);
    }
  };

  const handleUpload = async (files) => {
    setLoading(true);
    setError(null);

    const formData = new FormData();
    files.forEach(file => formData.append('files', file));

    try {
      const response = await axios.post(`${API_URL}/api/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });

      // Add new receipts to the beginning of the list
      setReceipts([...response.data, ...receipts]);
      await fetchSummary();
      setError(null);
    } catch (error) {
      console.error('Error uploading files:', error);
      setError('Failed to upload files. Please check the backend connection and try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleUpdate = () => {
    fetchReceipts();
    fetchSummary();
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>📊 GoodStewards - Sales Tax Refund Assistant</h1>
        <p className="subtitle">Upload receipts and invoices to extract and manage expense data</p>
      </header>

      {error && (
        <div className="error-banner">
          <span>⚠️ {error}</span>
          <button onClick={() => setError(null)}>×</button>
        </div>
      )}

      <main className="App-main">
        <div className="container">
          {summary && (
            <div className="summary-section">
              <div className="summary-card">
                <div className="summary-item">
                  <span className="summary-label">Total Receipts</span>
                  <span className="summary-value">{summary.total_receipts}</span>
                </div>
                <div className="summary-item">
                  <span className="summary-label">Total Tax Amount</span>
                  <span className="summary-value highlight">${summary.total_tax_amount?.toFixed(2)}</span>
                </div>
                <div className="summary-item">
                  <span className="summary-label">Total Amount</span>
                  <span className="summary-value">${summary.total_amount?.toFixed(2)}</span>
                </div>
              </div>
            </div>
          )}

          <FileUpload onUpload={handleUpload} loading={loading} />

          <ReceiptTable receipts={receipts} onUpdate={handleUpdate} />
        </div>
      </main>

      <footer className="App-footer">
        <p>Powered by FastAPI + React + PostgreSQL</p>
      </footer>
    </div>
  );
}

export default App;
