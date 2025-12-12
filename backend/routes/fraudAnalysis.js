const express = require('express');
const router = express.Router();
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const axios = require('axios');
const FormData = require('form-data');

const FraudReport = require('../models/FraudReport');

// Configure multer
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const uploadDir = 'uploads/';
    if (!fs.existsSync(uploadDir)) {
      fs.mkdirSync(uploadDir, { recursive: true });
    }
    cb(null, uploadDir);
  },
  filename: (req, file, cb) => {
    cb(null, `${Date.now()}-${file.originalname}`);
  }
});

const upload = multer({ 
  storage,
  fileFilter: (req, file, cb) => {
    const allowedTypes = ['image/jpeg', 'image/png', 'image/jpg'];
    if (allowedTypes.includes(file.mimetype)) {
      cb(null, true);
    } else {
      cb(new Error('Invalid file type. Only JPEG and PNG allowed.'));
    }
  },
  limits: { fileSize: 10 * 1024 * 1024 }
});

const PYTHON_SERVICE_URL = process.env.PYTHON_SERVICE_URL || 'http://localhost:8000';

// POST /api/fraud/upload - Upload and analyze image (Frontend endpoint)
router.post('/upload', upload.single('image'), async (req, res) => {
  try {
    console.log('[UPLOAD] Request received');
    if (!req.file) {
      console.log('[UPLOAD] No file provided');
      return res.status(400).json({ error: 'No image file provided' });
    }

    const imagePath = req.file.path;
    const fileName = req.file.filename;
    console.log('[UPLOAD] File received:', fileName);

    // Send image to Python ML service
    const formData = new FormData();
    formData.append('file', fs.createReadStream(imagePath));

    console.log('[UPLOAD] Sending to ML service:', `${PYTHON_SERVICE_URL}/api/analyze`);
    const mlResponse = await axios.post(
      `${PYTHON_SERVICE_URL}/api/analyze`,
      formData,
      {
        headers: formData.getHeaders(),
        timeout: 120000
      }
    );

    const mlResults = mlResponse.data;

    // Calculate final fraud score
    const fraudScore = calculateFraudScore(
      mlResults.ai_probability || 0,
      mlResults.prnu_noise_score || 0,
      mlResults.metadata_tampered ? 1 : 0,
      mlResults.anomaly_score || 0
    );

    // Create fraud report
    const fraudReport = new FraudReport({
      image_id: fileName,
      image_path: imagePath,
      ai_probability: mlResults.ai_probability || 0,
      prnu_noise_score: mlResults.prnu_noise_score || 0,
      metadata_tampered: mlResults.metadata_tampered || false,
      anomaly_score: mlResults.anomaly_score || 0,
      final_fraud_score: fraudScore,
      fraud_label: getFraudLabel(fraudScore),
      heatmap: mlResults.heatmap || null,
      metadata: mlResults.metadata || {},
      timestamp: new Date()
    });

    await fraudReport.save();

    // Return results to frontend
    res.json({
      status: 'completed',
      image_id: fraudReport._id,
      fraud_report_id: fraudReport._id,
      ai_probability: mlResults.ai_probability,
      prnu_noise_score: mlResults.prnu_noise_score,
      metadata_tampered: mlResults.metadata_tampered,
      anomaly_score: mlResults.anomaly_score,
      final_fraud_score: fraudScore,
      fraud_label: getFraudLabel(fraudScore),
      heatmap: mlResults.heatmap,
      metadata: formatMetadata(mlResults.metadata),
      risk_level: getRiskLevel(fraudScore)
    });

  } catch (error) {
    console.error('Error analyzing image:', error);
    res.status(500).json({
      error: 'Failed to analyze image',
      details: error.message
    });
  }
});

// GET /api/fraud/results/:id - Get results for frontend
router.get('/results/:id', async (req, res) => {
  try {
    const fraudReport = await FraudReport.findById(req.params.id);
    
    if (!fraudReport) {
      return res.status(404).json({ error: 'Report not found' });
    }

    res.json({
      status: 'completed',
      image_id: fraudReport._id,
      ai_probability: fraudReport.ai_probability,
      prnu_noise_score: fraudReport.prnu_noise_score,
      metadata_tampered: fraudReport.metadata_tampered,
      anomaly_score: fraudReport.anomaly_score,
      final_fraud_score: fraudReport.final_fraud_score,
      fraud_label: fraudReport.fraud_label,
      heatmap: fraudReport.heatmap,
      metadata: formatMetadata(fraudReport.metadata),
      risk_level: getRiskLevel(fraudReport.final_fraud_score),
      timestamp: fraudReport.timestamp
    });
  } catch (error) {
    res.status(500).json({ error: 'Failed to fetch results' });
  }
});

// POST /api/fraud/analyze - Upload and analyze image
router.post('/analyze', upload.single('image'), async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ error: 'No image file provided' });
    }

    const imagePath = req.file.path;
    const fileName = req.file.filename;

    // Send image to Python ML service
    const formData = new FormData();
    formData.append('file', fs.createReadStream(imagePath));

    const mlResponse = await axios.post(
      `${PYTHON_SERVICE_URL}/api/analyze`,
      formData,
      {
        headers: formData.getHeaders(),
        timeout: 120000
      }
    );

    const mlResults = mlResponse.data;

    // Calculate final fraud score
    const fraudScore = calculateFraudScore(
      mlResults.ai_probability || 0,
      mlResults.prnu_noise_score || 0,
      mlResults.metadata_tampered ? 1 : 0,
      mlResults.anomaly_score || 0
    );

    // Create fraud report
    const fraudReport = new FraudReport({
      image_id: fileName,
      image_path: imagePath,
      ai_probability: mlResults.ai_probability || 0,
      prnu_noise_score: mlResults.prnu_noise_score || 0,
      metadata_tampered: mlResults.metadata_tampered || false,
      anomaly_score: mlResults.anomaly_score || 0,
      final_fraud_score: fraudScore,
      fraud_label: getFraudLabel(fraudScore),
      heatmap: mlResults.heatmap || null,
      metadata: mlResults.metadata || {},
      timestamp: new Date()
    });

    await fraudReport.save();

    // Return results to frontend
    res.json({
      status: 'success',
      fraud_report_id: fraudReport._id,
      ai_probability: mlResults.ai_probability,
      prnu_noise_score: mlResults.prnu_noise_score,
      metadata_tampered: mlResults.metadata_tampered,
      anomaly_score: mlResults.anomaly_score,
      final_fraud_score: fraudScore,
      fraud_label: getFraudLabel(fraudScore),
      heatmap: mlResults.heatmap,
      metadata: formatMetadata(mlResults.metadata),
      risk_level: getRiskLevel(fraudScore)
    });

  } catch (error) {
    console.error('Error analyzing image:', error);
    res.status(500).json({
      error: 'Failed to analyze image',
      details: error.message
    });
  }
});

// GET /api/fraud/report/:id - Get fraud report by ID
router.get('/report/:id', async (req, res) => {
  try {
    const fraudReport = await FraudReport.findById(req.params.id);
    
    if (!fraudReport) {
      return res.status(404).json({ error: 'Report not found' });
    }

    res.json({
      status: 'success',
      report: fraudReport
    });
  } catch (error) {
    res.status(500).json({ error: 'Failed to fetch report' });
  }
});

// GET /api/fraud/reports - Get all fraud reports (with pagination)
router.get('/reports', async (req, res) => {
  try {
    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 10;
    const skip = (page - 1) * limit;

    const reports = await FraudReport.find()
      .skip(skip)
      .limit(limit)
      .sort({ timestamp: -1 });

    const total = await FraudReport.countDocuments();

    res.json({
      status: 'success',
      reports,
      pagination: {
        current_page: page,
        total_pages: Math.ceil(total / limit),
        total_reports: total
      }
    });
  } catch (error) {
    res.status(500).json({ error: 'Failed to fetch reports' });
  }
});

// DELETE /api/fraud/report/:id - Delete fraud report
router.delete('/report/:id', async (req, res) => {
  try {
    const fraudReport = await FraudReport.findByIdAndDelete(req.params.id);
    
    if (!fraudReport) {
      return res.status(404).json({ error: 'Report not found' });
    }

    // Delete image file
    if (fs.existsSync(fraudReport.image_path)) {
      fs.unlinkSync(fraudReport.image_path);
    }

    res.json({
      status: 'success',
      message: 'Report deleted successfully'
    });
  } catch (error) {
    res.status(500).json({ error: 'Failed to delete report' });
  }
});

// Helper Functions
function calculateFraudScore(ai_prob, prnu_score, metadata_flag, anomaly_score) {
  return Math.round(
    0.40 * (ai_prob * 100) +
    0.25 * (prnu_score * 100) +
    0.15 * (metadata_flag * 100) +
    0.20 * (anomaly_score * 100)
  );
}

function getFraudLabel(fraudScore) {
  if (fraudScore < 40) return 'Low Fraud Risk';
  if (fraudScore < 70) return 'Suspicious';
  return 'Highly AI-Manipulated';
}

function getRiskLevel(fraudScore) {
  if (fraudScore < 40) return 'low';
  if (fraudScore < 70) return 'medium';
  return 'high';
}

function formatMetadata(mlMetadata) {
  // Format raw ML metadata into frontend-friendly format
  if (!mlMetadata) return {};
  
  return {
    camera_model: mlMetadata.Model || mlMetadata.Make || 'Not available',
    focal_length: mlMetadata.FocalLength || 'Not available',
    gps: mlMetadata.GPSInfo || 'Not available',
    editing_software: mlMetadata.editing_software?.join(', ') || 'None detected',
    ai_tool_fingerprint: mlMetadata.ai_tool_fingerprints?.join(', ') || 'None detected',
    dimensions: mlMetadata.size ? `${mlMetadata.size[0]}x${mlMetadata.size[1]}` : 'Not available',
    color_space: mlMetadata.mode || 'Not available',
    compression: mlMetadata.format || 'Not available',
    timestamp: mlMetadata.timestamp || mlMetadata.DateTime || 'Not available'
  };
}

module.exports = router;
