import React, { useState } from 'react';
import FraudScoreCard from './FraudScoreCard';
import HeatmapViewer from './HeatmapViewer';
import MetadataTable from './MetadataTable';
import '../styles/components.css';

function ResultsDashboard({ results }) {
  const [activeTab, setActiveTab] = useState('overview');

  const getFraudLabel = (score) => {
    if (score < 40) return 'Low Fraud Risk';
    if (score < 70) return 'Suspicious';
    return 'Highly AI-Edited';
  };

  const getFraudColor = (score) => {
    if (score < 40) return '#10b981';
    if (score < 70) return '#f59e0b';
    return '#ef4444';
  };

  return (
    <div className="results-dashboard">
      <div className="dashboard-header">
        <h2>Fraud Detection Analysis Report</h2>
        <p className="report-id">Image ID: {results.image_id}</p>
      </div>

      <div className="dashboard-tabs">
        <button 
          className={`tab ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          Overview
        </button>
        <button 
          className={`tab ${activeTab === 'heatmap' ? 'active' : ''}`}
          onClick={() => setActiveTab('heatmap')}
        >
          Heatmap
        </button>
        <button 
          className={`tab ${activeTab === 'metadata' ? 'active' : ''}`}
          onClick={() => setActiveTab('metadata')}
        >
          Metadata
        </button>
      </div>

      <div className="dashboard-content">
        {activeTab === 'overview' && (
          <div className="overview-tab">
            <FraudScoreCard 
              score={results.final_fraud_score}
              label={getFraudLabel(results.final_fraud_score)}
              color={getFraudColor(results.final_fraud_score)}
            />

            <div className="metrics-grid">
              <div className="metric-card">
                <h4>AI Manipulation Score</h4>
                <div className="progress-bar">
                  <div 
                    className="progress-fill" 
                    style={{ width: `${results.ai_probability * 100}%` }}
                  ></div>
                </div>
                <p className="metric-value">{(results.ai_probability * 100).toFixed(1)}%</p>
              </div>

              <div className="metric-card">
                <h4>Camera Noise Score</h4>
                <div className="noise-badge">
                  {typeof results.prnu_noise_score === 'number' 
                    ? `${(results.prnu_noise_score * 100).toFixed(1)}%` 
                    : results.prnu_noise_score.toUpperCase()}
                </div>
                <p className="metric-description">
                  {(typeof results.prnu_noise_score === 'number' ? results.prnu_noise_score : 0) > 0.5
                    ? '✓ Normal camera noise detected' 
                    : '⚠ Unusual noise pattern'}
                </p>
              </div>

              <div className="metric-card">
                <h4>Metadata Status</h4>
                <div className={`status-badge ${results.metadata_tampered ? 'tampered' : 'clean'}`}>
                  {results.metadata_tampered ? 'TAMPERED' : 'CLEAN'}
                </div>
                <p className="metric-description">
                  {results.metadata_tampered 
                    ? '⚠ EXIF data modified or missing' 
                    : '✓ EXIF data intact'}
                </p>
              </div>

              <div className="metric-card">
                <h4>Anomaly Score</h4>
                <div className="progress-bar">
                  <div 
                    className="progress-fill" 
                    style={{ width: `${results.anomaly_score * 100}%` }}
                  ></div>
                </div>
                <p className="metric-value">{(results.anomaly_score * 100).toFixed(1)}%</p>
              </div>
            </div>

            <div className="fraud-analysis">
              <h3>Fraud Score Breakdown</h3>
              <div className="breakdown-formula">
                <p>
                  Final Score = 
                  <span className="formula-part">0.40 × {(results.ai_probability * 100).toFixed(1)}%</span> +
                  <span className="formula-part">0.25 × {results.prnu_noise_score}</span> +
                  <span className="formula-part">0.15 × {results.metadata_tampered ? '1' : '0'}</span> +
                  <span className="formula-part">0.20 × {(results.anomaly_score * 100).toFixed(1)}%</span>
                </p>
              </div>
              <p className="breakdown-result">
                = <strong>{results.final_fraud_score.toFixed(1)}</strong>
              </p>
            </div>

            <div className="recommendation">
              <h3>Recommendation</h3>
              <p className={`recommendation-text ${results.final_fraud_score >= 70 ? 'reject' : results.final_fraud_score >= 40 ? 'review' : 'approve'}`}>
                {results.final_fraud_score >= 70 
                  ? '🚫 REJECT - Highly likely to be AI-generated or manipulated'
                  : results.final_fraud_score >= 40
                  ? '⚠️ REVIEW - Requires manual verification'
                  : '✅ APPROVE - Low fraud risk detected'}
              </p>
            </div>
          </div>
        )}

        {activeTab === 'heatmap' && (
          <HeatmapViewer heatmap={results.heatmap} />
        )}

        {activeTab === 'metadata' && (
          <MetadataTable metadata={results.metadata} />
        )}
      </div>

      <div className="dashboard-footer">
        <p>Analysis completed at: {new Date(results.timestamp).toLocaleString()}</p>
      </div>
    </div>
  );
}

export default ResultsDashboard;
