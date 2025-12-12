import React, { useState } from 'react';
import '../styles/components.css';

function HeatmapViewer({ heatmap }) {
  const [opacity, setOpacity] = useState(0.7);

  return (
    <div className="heatmap-viewer">
      <div className="heatmap-container">
        <div className="heatmap-image-wrapper">
          {heatmap ? (
            <>
              <img 
                src={`data:image/png;base64,${heatmap}`} 
                alt="Manipulation Heatmap"
                className="heatmap-image"
              />
              <div className="heatmap-controls">
                <label>Heatmap Opacity:</label>
                <input 
                  type="range" 
                  min="0" 
                  max="1" 
                  step="0.1" 
                  value={opacity}
                  onChange={(e) => setOpacity(e.target.value)}
                  className="opacity-slider"
                />
                <span>{Math.round(opacity * 100)}%</span>
              </div>
            </>
          ) : (
            <div className="no-heatmap">
              <p>Heatmap not available</p>
            </div>
          )}
        </div>
      </div>

      <div className="heatmap-legend">
        <h4>Heatmap Legend</h4>
        <div className="legend-items">
          <div className="legend-item">
            <div className="legend-color" style={{ backgroundColor: '#ff0000' }}></div>
            <span>High Manipulation Probability</span>
          </div>
          <div className="legend-item">
            <div className="legend-color" style={{ backgroundColor: '#ffff00' }}></div>
            <span>Medium Manipulation Probability</span>
          </div>
          <div className="legend-item">
            <div className="legend-color" style={{ backgroundColor: '#00ff00' }}></div>
            <span>Low Manipulation Probability</span>
          </div>
        </div>
      </div>

      <div className="heatmap-info">
        <h4>How to Read the Heatmap</h4>
        <ul>
          <li>Red areas indicate regions with high probability of AI manipulation</li>
          <li>Yellow areas show moderate manipulation indicators</li>
          <li>Green areas appear authentic with minimal manipulation</li>
          <li>The heatmap is generated using Grad-CAM visualization</li>
        </ul>
      </div>
    </div>
  );
}

export default HeatmapViewer;
