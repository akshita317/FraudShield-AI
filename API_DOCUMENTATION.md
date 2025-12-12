# FraudShield AI - API Documentation

## Base URLs
- **Backend API**: `http://localhost:5000/api`
- **ML Service**: `http://localhost:8000/api`

---

## 🔵 Backend API Endpoints

### 1. Health Check
```
GET /health
```

**Response:**
```json
{
  "status": "Backend server is running"
}
```

---

### 2. Analyze Image for Fraud
```
POST /fraud/analyze
```

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body Parameters:
  - `image` (File, required): Image file (JPEG/PNG, max 10MB)

**Response:**
```json
{
  "status": "success",
  "fraud_report_id": "uuid",
  "ai_probability": 0.87,
  "prnu_noise_score": 0.42,
  "metadata_tampered": true,
  "anomaly_score": 0.65,
  "final_fraud_score": 85,
  "fraud_label": "Highly AI-Manipulated",
  "heatmap": "base64_encoded_image",
  "metadata": {
    "camera_model": "iPhone 12",
    "focal_length": "4.2mm",
    "iso": "ISO-200",
    "shutter_speed": "1/60",
    "editing_software": ["photoshop"],
    "ai_tool_fingerprints": []
  },
  "risk_level": "high"
}
```

---

### 3. Get Fraud Report by ID
```
GET /fraud/report/:id
```

**Response:**
```json
{
  "status": "success",
  "report": {
    "_id": "uuid",
    "image_id": "filename",
    "ai_probability": 0.87,
    "prnu_noise_score": 0.42,
    "metadata_tampered": true,
    "anomaly_score": 0.65,
    "final_fraud_score": 85,
    "fraud_label": "Highly AI-Manipulated",
    "timestamp": "2025-11-28T10:30:00Z",
    "is_reviewed": false,
    "review_notes": ""
  }
}
```

---

### 4. Get All Fraud Reports
```
GET /fraud/reports?page=1&limit=10
```

**Query Parameters:**
- `page` (integer): Page number (default: 1)
- `limit` (integer): Items per page (default: 10)

**Response:**
```json
{
  "status": "success",
  "reports": [
    {
      "_id": "uuid",
      "image_id": "filename",
      "final_fraud_score": 85,
      "fraud_label": "Highly AI-Manipulated",
      "timestamp": "2025-11-28T10:30:00Z"
    }
  ],
  "pagination": {
    "current_page": 1,
    "total_pages": 5,
    "total_reports": 47
  }
}
```

---

### 5. Delete Fraud Report
```
DELETE /fraud/report/:id
```

**Response:**
```json
{
  "status": "success",
  "message": "Report deleted successfully"
}
```

---

## 🟣 ML Service API Endpoints

### 1. Health Check
```
GET /health
```

**Response:**
```json
{
  "status": "ML Service is running",
  "models_loaded": true
}
```

---

### 2. Full Image Analysis
```
POST /api/analyze
```

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` (Image file)

**Response:**
```json
{
  "status": "success",
  "ai_probability": 0.87,
  "ai_heatmap": "base64_image",
  "prnu_noise_score": 0.42,
  "prnu_flag": true,
  "metadata_tampered": true,
  "metadata": {
    "camera_model": "iPhone 12",
    "focal_length": "4.2mm",
    "editing_software": ["photoshop"]
  },
  "anomaly_score": 0.65,
  "anomaly_regions": [
    {
      "x": 100,
      "y": 150,
      "width": 200,
      "height": 180,
      "anomaly_score": 0.72
    }
  ],
  "heatmap": "base64_image"
}
```

---

### 3. AI Manipulation Detection Only
```
POST /api/analyze/ai-manipulation
```

**Response:**
```json
{
  "status": "success",
  "ai_probability": 0.87,
  "heatmap": "base64_image",
  "detected_regions": [
    {
      "x": 50,
      "y": 60,
      "width": 150,
      "height": 120,
      "confidence": 0.92
    }
  ]
}
```

---

### 4. PRNU Analysis Only
```
POST /api/analyze/prnu
```

**Response:**
```json
{
  "status": "success",
  "noise_score": 0.42,
  "is_suspicious": true,
  "confidence": 0.82
}
```

---

### 5. Metadata Analysis Only
```
POST /api/analyze/metadata
```

**Response:**
```json
{
  "status": "success",
  "is_tampered": true,
  "metadata": {
    "camera_model": "iPhone 12",
    "focal_length": "4.2mm",
    "iso": "ISO-200"
  },
  "editing_software": ["photoshop"],
  "ai_tool_fingerprints": []
}
```

---

### 6. Anomaly Detection Only
```
POST /api/analyze/anomaly
```

**Response:**
```json
{
  "status": "success",
  "anomaly_score": 0.65,
  "is_anomalous": true,
  "regions": [
    {
      "x": 100,
      "y": 150,
      "width": 200,
      "height": 180,
      "anomaly_score": 0.72
    }
  ]
}
```

---

### 7. Models Status
```
GET /api/models/status
```

**Response:**
```json
{
  "status": "success",
  "models": {
    "ai_manipulation_detector": true,
    "prnu_detector": true,
    "metadata_analyzer": true,
    "anomaly_detector": true
  }
}
```

---

## Error Handling

### Common Error Responses

**400 - Bad Request**
```json
{
  "error": "No image file provided"
}
```

**500 - Server Error**
```json
{
  "error": "Failed to analyze image",
  "details": "Error message here"
}
```

---

## Fraud Score Calculation

```
Fraud Score = (0.40 × AI_Probability) + 
              (0.25 × PRNU_Score) + 
              (0.15 × Metadata_Tampering) + 
              (0.20 × Anomaly_Score)

Range: 0-100
- 0-40: Low fraud risk
- 40-70: Suspicious
- 70-100: Highly AI-manipulated
```

---

## Authentication (Future)

Add JWT token in Authorization header:
```
Authorization: Bearer <token>
```

---

## Rate Limiting (Future)

- 100 requests per hour per IP
- 10MB max file size per request

---

## CORS Headers

All responses include:
```
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST, DELETE, OPTIONS
Access-Control-Allow-Headers: Content-Type
```
