# FraudShield AI - Setup & Deployment Guide

## 📋 Prerequisites

### System Requirements
- **OS**: Windows, macOS, or Linux
- **RAM**: 8GB minimum (16GB recommended)
- **Storage**: 10GB+ for models and data
- **GPU**: Optional (NVIDIA GPU for faster ML inference)

### Required Software
- **Node.js**: v18+ (https://nodejs.org/)
- **Python**: v3.10+ (https://www.python.org/)
- **MongoDB**: v5+ (https://www.mongodb.com/)
- **Docker**: (Optional, for containerized deployment)

---

## 🚀 Quick Start (Local Development)

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/fraudshield-ai.git
cd fraudshield-ai
```

### 2. Install Backend Dependencies
```bash
cd backend
npm install
cd ..
```

### 3. Install Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

### 4. Install ML Service Dependencies
```bash
cd ml_service
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
cd ..
```

### 5. Setup Environment Variables

**Backend (.env):**
```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env`:
```
PORT=5000
NODE_ENV=development
MONGODB_URI=mongodb://localhost:27017/fraudshield
PYTHON_SERVICE_URL=http://localhost:8000
CORS_ORIGIN=http://localhost:3000
```

**Frontend (.env.local):**
```bash
cp frontend/.env.example frontend/.env.local
```

Edit `frontend/.env.local`:
```
REACT_APP_API_URL=http://localhost:5000
REACT_APP_ML_SERVICE_URL=http://localhost:8000
```

**ML Service (.env):**
```bash
cp ml_service/.env.example ml_service/.env
```

### 6. Start MongoDB

**Option A: Local MongoDB**
```bash
mongod --port 27017
```

**Option B: Docker**
```bash
docker run -d -p 27017:27017 --name mongodb mongo:6.0
```

### 7. Start ML Service
```bash
cd ml_service

# Activate venv (if not already)
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

python main.py
# Server runs on http://localhost:8000
```

### 8. Start Backend Server
```bash
cd backend
npm start
# Server runs on http://localhost:5000
```

### 9. Start Frontend
```bash
cd frontend
npm start
# Browser opens at http://localhost:3000
```

---

## 🐳 Docker Deployment

### Build and Run with Docker Compose
```bash
# Build images
docker-compose build

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Access Services
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000
- ML Service: http://localhost:8000
- MongoDB: mongodb://localhost:27017

---

## ☁️ Cloud Deployment

### Deploy on AWS

#### Using EC2 + RDS MongoDB
1. Create EC2 instance (Ubuntu 22.04, t3.medium or larger)
2. Create RDS MongoDB instance
3. SSH into instance and clone repository
4. Install Node.js and Python
5. Configure environment variables with RDS connection
6. Use PM2 for process management:

```bash
npm install -g pm2

pm2 start backend/server.js --name "fraudshield-backend"
pm2 start "python ml_service/main.py" --name "fraudshield-ml"
pm2 start "npm run start" --name "fraudshield-frontend" --cwd frontend/

pm2 save
pm2 startup
```

#### Using ECS + ECR
```bash
# Build images
docker build -t fraudshield-backend ./backend
docker build -t fraudshield-ml-service ./ml_service
docker build -t fraudshield-frontend ./frontend

# Tag for ECR
docker tag fraudshield-backend:latest <account-id>.dkr.ecr.<region>.amazonaws.com/fraudshield-backend:latest

# Push to ECR
aws ecr get-login-password | docker login --username AWS --password-stdin <account-id>.dkr.ecr.<region>.amazonaws.com
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/fraudshield-backend:latest
```

### Deploy on Heroku

#### Backend
```bash
cd backend
heroku create fraudshield-backend
heroku addons:create mongolab:sandbox
git push heroku main
heroku config:set CORS_ORIGIN=https://fraudshield-frontend.herokuapp.com
```

#### Frontend
```bash
cd frontend
heroku create fraudshield-frontend
heroku buildpacks:add mars/create-react-app
heroku config:set REACT_APP_API_URL=https://fraudshield-backend.herokuapp.com
git push heroku main
```

### Deploy on Google Cloud (Cloud Run)

#### Backend
```bash
gcloud builds submit --tag gcr.io/<project-id>/fraudshield-backend ./backend
gcloud run deploy fraudshield-backend --image gcr.io/<project-id>/fraudshield-backend --platform managed --region us-central1
```

#### ML Service
```bash
gcloud builds submit --tag gcr.io/<project-id>/fraudshield-ml ./ml_service
gcloud run deploy fraudshield-ml --image gcr.io/<project-id>/fraudshield-ml --platform managed --region us-central1
```

---

## 🔧 Configuration

### Backend Configuration
**File**: `backend/.env`

```env
# Server
PORT=5000
NODE_ENV=production
LOG_LEVEL=info

# Database
MONGODB_URI=mongodb+srv://user:password@cluster.mongodb.net/fraudshield?retryWrites=true&w=majority
DB_NAME=fraudshield
DB_COLLECTION=fraud_reports

# ML Service
PYTHON_SERVICE_URL=http://ml-service:8000
ML_SERVICE_TIMEOUT=30000

# Security
JWT_SECRET=your_super_secret_jwt_key_here
JWT_EXPIRY=7d

# CORS
CORS_ORIGIN=https://yourfrontend.com
CORS_CREDENTIALS=true

# File Upload
MAX_FILE_SIZE=10485760
UPLOAD_DIR=./uploads

# API Keys (for future integrations)
SENDGRID_API_KEY=optional
```

### ML Service Configuration
**File**: `ml_service/.env`

```env
PYTHON_PORT=8000
PYTHON_ENV=production
LOG_LEVEL=INFO

# Model paths
AI_DETECTOR_MODEL=models/ai_manipulation_model.pth
ANOMALY_DETECTOR_MODEL=models/autoencoder_anomaly.pth

# Performance
MAX_IMAGE_SIZE=10485760
INFERENCE_DEVICE=cuda  # or cpu
NUM_WORKERS=4
```

### Frontend Configuration
**File**: `frontend/.env.production`

```env
REACT_APP_API_URL=https://api.yourdomain.com
REACT_APP_ML_SERVICE_URL=https://ml-api.yourdomain.com
REACT_APP_ENV=production
REACT_APP_VERSION=1.0.0
```

---

## 📊 Database Setup

### Create Collections
```javascript
// MongoDB: Create indexes for better performance
db.createCollection("fraud_reports", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["image_id", "final_fraud_score"],
      properties: {
        _id: { bsonType: "objectId" },
        image_id: { bsonType: "string" },
        final_fraud_score: { bsonType: "double" },
        timestamp: { bsonType: "date" }
      }
    }
  }
});

db.fraud_reports.createIndex({ "timestamp": -1 });
db.fraud_reports.createIndex({ "final_fraud_score": -1 });
db.fraud_reports.createIndex({ "user_id": 1 });
```

---

## 🧪 Testing

### Test Backend
```bash
cd backend
npm test
```

### Test ML Service
```bash
cd ml_service
source venv/bin/activate
pytest tests/
```

### Test Frontend
```bash
cd frontend
npm test
```

---

## 📈 Monitoring & Logging

### Backend Logging
- Use PM2 monitoring: `pm2 monit`
- Logs location: `backend/logs/`

### ML Service Monitoring
- FastAPI docs: http://localhost:8000/docs
- Health check: http://localhost:8000/health

### Database Monitoring
- MongoDB Atlas: https://cloud.mongodb.com/
- Local: `mongosh` CLI

---

## 🔐 Security Checklist

- [ ] Set strong JWT secret
- [ ] Enable HTTPS in production
- [ ] Configure CORS properly
- [ ] Implement rate limiting
- [ ] Validate file uploads
- [ ] Sanitize user inputs
- [ ] Use environment variables for secrets
- [ ] Enable MongoDB authentication
- [ ] Set up database backups
- [ ] Implement authentication for API
- [ ] Use CORS headers correctly
- [ ] Keep dependencies updated

---

## 📝 Troubleshooting

### Backend won't start
```bash
# Check if port is in use
lsof -i :5000  # macOS/Linux
netstat -ano | findstr :5000  # Windows

# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### ML Service connection error
```bash
# Check if service is running
curl http://localhost:8000/health

# Check logs
tail -f ml_service/logs/app.log
```

### MongoDB connection failed
```bash
# Verify MongoDB is running
ps aux | grep mongod

# Check connection string
mongosh "mongodb://localhost:27017/fraudshield"
```

### Port conflicts
```bash
# Change ports in .env files and docker-compose.yml
```

---

## 📚 API Documentation

See [API_DOCUMENTATION.md](./API_DOCUMENTATION.md) for detailed endpoint documentation.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests
5. Submit a pull request

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🎯 Next Steps

1. [ ] Download and prepare training datasets
2. [ ] Train ML models (see `ml_service/training/README.md`)
3. [ ] Configure production database
4. [ ] Set up CI/CD pipeline
5. [ ] Deploy to cloud platform
6. [ ] Configure domain and SSL/TLS
7. [ ] Set up monitoring and alerts

---

**For more help, open an issue on GitHub or check the documentation.**
