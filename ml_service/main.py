from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from dotenv import load_dotenv
import numpy as np
from PIL import Image
import io
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import detection modules
from ml_modules.ai_manipulation_detector import AIManipulationDetector
from ml_modules.prnu_detector import PRNUDetector
from ml_modules.metadata_analyzer import MetadataAnalyzer
from ml_modules.anomaly_detector import AnomalyDetector

# Initialize FastAPI app
app = FastAPI(
    title="FraudShield AI - ML Service",
    description="ML service for detecting AI-generated and manipulated images",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ML models
ai_detector = AIManipulationDetector()
prnu_detector = PRNUDetector()
metadata_analyzer = MetadataAnalyzer()
anomaly_detector = AnomalyDetector()

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ML Service is running",
        "models_loaded": True
    }

@app.post("/api/analyze")
async def analyze_image(file: UploadFile = File(...)):
    """
    Analyze image for fraud indicators
    
    Returns:
        - ai_probability: Probability image is AI-generated (0-1)
        - prnu_noise_score: Camera noise authenticity (0-1)
        - metadata_tampered: Whether metadata shows signs of tampering
        - anomaly_score: Anomaly detection score (0-1)
        - heatmap: Base64 encoded heatmap of detected manipulations
        - metadata: EXIF and metadata analysis results
    """
    try:
        # Read uploaded image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert('RGB')
        image_array = np.array(image)
        
        logger.info(f"Processing image: {file.filename}")
        
        # Run all detection modules in parallel
        ai_result = ai_detector.detect(image_array)
        prnu_result = prnu_detector.detect(image_array)
        metadata_result = metadata_analyzer.analyze(io.BytesIO(contents))
        anomaly_result = anomaly_detector.detect(image_array)
        
        # Prepare response
        response = {
            "status": "success",
            "ai_probability": float(ai_result["probability"]),
            "ai_heatmap": ai_result["heatmap"],
            "prnu_noise_score": float(prnu_result["noise_score"]),
            "prnu_flag": prnu_result["is_suspicious"],
            "metadata_tampered": metadata_result["is_tampered"],
            "metadata": metadata_result["details"],
            "anomaly_score": float(anomaly_result["score"]),
            "anomaly_regions": anomaly_result["regions"],
            "heatmap": ai_result["heatmap"]  # For frontend display
        }
        
        return JSONResponse(content=response)
        
    except Exception as e:
        logger.error(f"Error analyzing image: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze/ai-manipulation")
async def analyze_ai_manipulation(file: UploadFile = File(...)):
    """Analyze AI manipulation detection only"""
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert('RGB')
        image_array = np.array(image)
        
        result = ai_detector.detect(image_array)
        
        return JSONResponse(content={
            "status": "success",
            "ai_probability": float(result["probability"]),
            "heatmap": result["heatmap"],
            "detected_regions": result["regions"]
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze/prnu")
async def analyze_prnu(file: UploadFile = File(...)):
    """Analyze PRNU camera noise signature"""
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert('RGB')
        image_array = np.array(image)
        
        result = prnu_detector.detect(image_array)
        
        return JSONResponse(content={
            "status": "success",
            "noise_score": float(result["noise_score"]),
            "is_suspicious": result["is_suspicious"],
            "confidence": float(result["confidence"])
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze/metadata")
async def analyze_metadata(file: UploadFile = File(...)):
    """Analyze EXIF and metadata"""
    try:
        contents = await file.read()
        result = metadata_analyzer.analyze(io.BytesIO(contents))
        
        return JSONResponse(content={
            "status": "success",
            "is_tampered": result["is_tampered"],
            "metadata": result["details"],
            "editing_software": result.get("editing_software", []),
            "ai_tool_fingerprints": result.get("ai_tool_fingerprints", [])
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze/anomaly")
async def analyze_anomaly(file: UploadFile = File(...)):
    """Analyze product anomalies"""
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert('RGB')
        image_array = np.array(image)
        
        result = anomaly_detector.detect(image_array)
        
        return JSONResponse(content={
            "status": "success",
            "anomaly_score": float(result["score"]),
            "is_anomalous": result["is_anomalous"],
            "regions": result["regions"]
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/models/status")
async def models_status():
    """Get status of all loaded ML models"""
    return JSONResponse(content={
        "status": "success",
        "models": {
            "ai_manipulation_detector": ai_detector.is_loaded(),
            "prnu_detector": prnu_detector.is_loaded(),
            "metadata_analyzer": metadata_analyzer.is_loaded(),
            "anomaly_detector": anomaly_detector.is_loaded()
        }
    })

if __name__ == "__main__":
    port = int(os.getenv("PYTHON_PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
