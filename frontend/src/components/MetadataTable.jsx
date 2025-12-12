import React from 'react';
import '../styles/components.css';

function MetadataTable({ metadata }) {
  const metadataItems = [
    { label: 'Camera Model', value: metadata?.camera_model || 'Not available' },
    { label: 'Focal Length', value: metadata?.focal_length || 'Not available' },
    { label: 'GPS Data', value: metadata?.gps || 'Not available' },
    { label: 'Editing Software', value: metadata?.editing_software || 'None detected' },
    { label: 'AI Tool Fingerprint', value: metadata?.ai_tool_fingerprint || 'None detected' },
    { label: 'Image Dimensions', value: metadata?.dimensions || 'Not available' },
    { label: 'Color Space', value: metadata?.color_space || 'Not available' },
    { label: 'Compression', value: metadata?.compression || 'Not available' },
  ];

  return (
    <div className="metadata-table">
      <h3>Image Metadata Analysis</h3>
      
      <div className="metadata-grid">
        {metadataItems.map((item, index) => (
          <div key={index} className="metadata-item">
            <div className="metadata-label">{item.label}</div>
            <div className="metadata-value">{item.value}</div>
          </div>
        ))}
      </div>

      <div className="metadata-info">
        <h4>Metadata Interpretation</h4>
        <ul>
          <li>
            <strong>Camera Model:</strong> AI-generated images typically lack camera model information
          </li>
          <li>
            <strong>Focal Length:</strong> Missing or inconsistent focal length may indicate manipulation
          </li>
          <li>
            <strong>GPS Data:</strong> Absence of GPS data is common in AI-generated images
          </li>
          <li>
            <strong>Editing Software:</strong> Presence of editing tools like Photoshop, Picsart, or Remove.bg indicates manipulation
          </li>
          <li>
            <strong>AI Tool Fingerprint:</strong> Signatures from Stable Diffusion, DALL-E, or other AI tools are red flags
          </li>
        </ul>
      </div>

      <div className="metadata-warning">
        <p>
          ⚠️ <strong>Note:</strong> Modern smartphones often strip EXIF data for privacy reasons. 
          Absence of metadata alone is not conclusive evidence of fraud.
        </p>
      </div>
    </div>
  );
}

export default MetadataTable;
