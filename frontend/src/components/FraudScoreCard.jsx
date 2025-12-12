import React from 'react';
import '../styles/components.css';

function FraudScoreCard({ score, label, color }) {
  const radius = 45;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (score / 100) * circumference;

  return (
    <div className="fraud-score-card">
      <div className="score-circle-container">
        <svg width="120" height="120" className="score-circle">
          <circle
            cx="60"
            cy="60"
            r={radius}
            fill="none"
            stroke="#e5e7eb"
            strokeWidth="8"
          />
          <circle
            cx="60"
            cy="60"
            r={radius}
            fill="none"
            stroke={color}
            strokeWidth="8"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            style={{ transition: 'stroke-dashoffset 0.5s ease' }}
          />
        </svg>
        <div className="score-text">
          <span className="score-number">{score.toFixed(0)}</span>
          <span className="score-unit">%</span>
        </div>
      </div>
      
      <div className="score-info">
        <h3 className="score-label" style={{ color }}>
          {label}
        </h3>
        <p className="score-description">
          {score < 40 
            ? 'Image appears to be authentic with minimal manipulation detected.'
            : score < 70
            ? 'Image shows signs of manipulation. Manual review recommended.'
            : 'Image is highly likely to be AI-generated or heavily manipulated.'}
        </p>
      </div>
    </div>
  );
}

export default FraudScoreCard;
