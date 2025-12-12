const mongoose = require('mongoose');

const fraudReportSchema = new mongoose.Schema({
  image_id: {
    type: String,
    required: true,
    unique: true
  },
  image_path: {
    type: String,
    required: true
  },
  ai_probability: {
    type: Number,
    min: 0,
    max: 1,
    default: 0
  },
  prnu_noise_score: {
    type: Number,
    min: 0,
    max: 1,
    default: 0
  },
  metadata_tampered: {
    type: Boolean,
    default: false
  },
  anomaly_score: {
    type: Number,
    min: 0,
    max: 1,
    default: 0
  },
  final_fraud_score: {
    type: Number,
    min: 0,
    max: 100,
    required: true
  },
  fraud_label: {
    type: String,
    enum: ['Low Fraud Risk', 'Suspicious', 'Highly AI-Manipulated'],
    required: true
  },
  heatmap: {
    type: String, // Base64 encoded image or URL
    default: null
  },
  metadata: {
    camera_model: String,
    focal_length: String,
    iso: String,
    shutter_speed: String,
    gps: String,
    timestamp: String,
    editing_software: [String],
    ai_tool_fingerprints: [String]
  },
  timestamp: {
    type: Date,
    default: Date.now
  },
  user_id: {
    type: String,
    default: 'anonymous'
  },
  is_reviewed: {
    type: Boolean,
    default: false
  },
  review_notes: {
    type: String,
    default: ''
  }
});

// Indexes for faster queries
fraudReportSchema.index({ timestamp: -1 });
fraudReportSchema.index({ final_fraud_score: -1 });
fraudReportSchema.index({ user_id: 1 });

module.exports = mongoose.model('FraudReport', fraudReportSchema);
