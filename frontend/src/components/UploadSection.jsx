import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import '../styles/components.css';

function UploadSection({ onUpload, isLoading }) {
  const onDrop = useCallback(acceptedFiles => {
    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0];
      
      // Validate file type
      if (!file.type.startsWith('image/')) {
        alert('Please upload an image file');
        return;
      }

      // Validate file size (max 10MB)
      if (file.size > 10 * 1024 * 1024) {
        alert('File size must be less than 10MB');
        return;
      }

      onUpload(file);
    }
  }, [onUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.gif', '.webp']
    },
    disabled: isLoading,
    multiple: false
  });

  return (
    <div className="upload-section">
      <div 
        {...getRootProps()} 
        className={`dropzone ${isDragActive ? 'active' : ''} ${isLoading ? 'disabled' : ''}`}
      >
        <input {...getInputProps()} />
        
        {isLoading ? (
          <div className="upload-loading">
            <div className="spinner"></div>
            <p>Processing your image...</p>
          </div>
        ) : (
          <div className="upload-content">
            <div className="upload-icon">📸</div>
            <h3>Drag & Drop Your Image Here</h3>
            <p>or click to select a file</p>
            <p className="upload-hint">
              Supported formats: JPG, PNG, GIF, WebP (Max 10MB)
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export default UploadSection;
