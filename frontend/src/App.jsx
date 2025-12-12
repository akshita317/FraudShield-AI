import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import HomePage from './pages/HomePage';
import ResultsPage from './pages/ResultsPage';
import './styles/App.css';

function App() {
  const [uploadedImageId, setUploadedImageId] = useState(null);

  return (
    <Router>
      <div className="app-container">
        <header className="app-header">
          <div className="header-content">
            <h1>🛡️ FraudShield AI</h1>
            <p>Detecting AI-Generated Fake Product Damage Images</p>
          </div>
        </header>

        <main className="app-main">
          <Routes>
            <Route 
              path="/" 
              element={<HomePage onImageUploaded={setUploadedImageId} />} 
            />
            <Route 
              path="/results/:imageId" 
              element={<ResultsPage />} 
            />
          </Routes>
        </main>

        <footer className="app-footer">
          <p>&copy; 2025 FraudShield AI. All rights reserved.</p>
        </footer>
      </div>
    </Router>
  );
}

export default App;
