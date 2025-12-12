import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import UploadSection from '../components/UploadSection';
import toast, { Toaster } from 'react-hot-toast';
import { uploadImage, pollResults } from '../services/api';
import '../styles/components.css';

function HomePage({ onImageUploaded }) {
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);

  const handleImageUpload = async (file) => {
    setIsLoading(true);
    const loadingToast = toast.loading('Uploading image...');

    try {
      // Upload image
      const uploadResponse = await uploadImage(file);
      const imageId = uploadResponse.image_id;
      
      toast.success('Image uploaded! Analyzing...', { id: loadingToast });

      // Poll for results
      const results = await pollResults(imageId);
      
      toast.success('Analysis complete!', { id: loadingToast });
      onImageUploaded(imageId);
      
      // Navigate to results page
      navigate(`/results/${imageId}`);
    } catch (error) {
      toast.error(error.message || 'Upload failed. Please try again.', { id: loadingToast });
      console.error('Upload error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="home-page">
      <Toaster position="top-right" />
      
      <div className="home-content">
        <div className="hero-section">
          <h2>Upload Product Image for Fraud Detection</h2>
          <p>
            Our AI-powered system analyzes images to detect manipulation, 
            AI generation, and metadata tampering.
          </p>
        </div>

        <UploadSection 
          onUpload={handleImageUpload} 
          isLoading={isLoading}
        />

        <div className="info-section">
          <div className="info-grid">
            <div className="info-card">
              <h3>🤖 AI Detection</h3>
              <p>Identifies AI-generated and manipulated images using deep learning</p>
            </div>
            <div className="info-card">
              <h3>�� Noise Analysis</h3>
              <p>Analyzes camera fingerprints and PRNU noise patterns</p>
            </div>
            <div className="info-card">
              <h3>📋 Metadata Check</h3>
              <p>Examines EXIF data and editing software signatures</p>
            </div>
            <div className="info-card">
              <h3>🔍 Anomaly Detection</h3>
              <p>Detects unusual patterns in product images</p>
            </div>
          </div>
        </div>

        <div className="how-it-works">
          <h3>How It Works</h3>
          <ol>
            <li>Upload an image of a damaged product</li>
            <li>Our ML models analyze the image across 4 dimensions</li>
            <li>Get a comprehensive fraud score and detailed report</li>
            <li>View heatmaps and metadata analysis</li>
          </ol>
        </div>
      </div>
    </div>
  );
}

export default HomePage;
