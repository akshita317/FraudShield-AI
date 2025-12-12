import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getResults } from '../services/api';
import ResultsDashboard from '../components/ResultsDashboard';
import toast, { Toaster } from 'react-hot-toast';
import '../styles/components.css';

function ResultsPage() {
  const { imageId } = useParams();
  const navigate = useNavigate();
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchResults = async () => {
      try {
        const data = await getResults(imageId);
        setResults(data);
      } catch (err) {
        setError(err.message || 'Failed to fetch results');
        toast.error('Failed to load results');
      } finally {
        setLoading(false);
      }
    };

    fetchResults();
  }, [imageId]);

  if (loading) {
    return (
      <div className="results-page loading">
        <Toaster position="top-right" />
        <div className="spinner"></div>
        <p>Analyzing image...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="results-page error">
        <Toaster position="top-right" />
        <div className="error-container">
          <h2>Error Loading Results</h2>
          <p>{error}</p>
          <button onClick={() => navigate('/')}>Go Back</button>
        </div>
      </div>
    );
  }

  return (
    <div className="results-page">
      <Toaster position="top-right" />
      {results && <ResultsDashboard results={results} />}
      <button className="back-button" onClick={() => navigate('/')}>
        ← Upload Another Image
      </button>
    </div>
  );
}

export default ResultsPage;
