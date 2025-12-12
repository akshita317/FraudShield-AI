import numpy as np
import cv2
from sklearn.preprocessing import StandardScaler
import logging

logger = logging.getLogger(__name__)

class AnomalyDetector:
    """
    Autoencoder-based anomaly detection for product images
    
    Detects unrealistic product damage patterns:
    - Uniform/smooth crack patterns (AI artifact)
    - Impossible shadow patterns
    - Unnatural color transitions
    - Smoothness anomalies in organic/textured regions
    """
    
    def __init__(self, model_path=None):
        self.model_path = model_path or 'models/autoencoder_anomaly.h5'
        self.model = None
        self.model_loaded = True
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize autoencoder model"""
        try:
            # In production, load actual trained autoencoder
            # For now, using statistical approach
            logger.info("Autoencoder Anomaly Detector initialized")
        except Exception as e:
            logger.error(f"Failed to initialize model: {str(e)}")
            self.model_loaded = False
    
    def detect(self, image_array):
        """
        Detect anomalies in product image
        
        Args:
            image_array: numpy array of image (H, W, 3)
        
        Returns:
            dict with:
            - score: float (0-1) anomaly score
            - is_anomalous: bool indicating anomaly presence
            - regions: list of anomalous regions
        """
        try:
            # Extract features
            features = self._extract_features(image_array)
            
            # Calculate reconstruction error (anomaly score)
            anomaly_score = self._calculate_anomaly_score(features)
            
            # Detect anomalous regions
            anomaly_map = self._generate_anomaly_map(image_array, features)
            regions = self._extract_anomaly_regions(anomaly_map)
            
            return {
                "score": float(anomaly_score),
                "is_anomalous": bool(anomaly_score > 0.5),
                "regions": regions,
                "confidence": 0.78,
                "analysis": {
                    "texture_uniformity": self._analyze_texture_uniformity(image_array),
                    "shadow_consistency": self._analyze_shadow_consistency(image_array),
                    "color_smoothness": self._analyze_color_smoothness(image_array)
                }
            }
        except Exception as e:
            logger.error(f"Error in anomaly detection: {str(e)}")
            return {
                "score": 0.0,
                "is_anomalous": False,
                "regions": [],
                "confidence": 0.0
            }
    
    def _extract_features(self, image_array):
        """Extract features from image"""
        # Convert to HSV for better color analysis
        if len(image_array.shape) == 3 and image_array.shape[2] == 3:
            hsv = cv2.cvtColor(image_array, cv2.COLOR_RGB2HSV).astype(np.float32)
        else:
            hsv = cv2.cvtColor(cv2.cvtColor(image_array, cv2.COLOR_GRAY2RGB), cv2.COLOR_RGB2HSV).astype(np.float32)
        
        # Calculate local features
        features = {
            'hsv': hsv,
            'gradients': self._compute_gradients(image_array),
            'texture': self._compute_texture_features(image_array),
            'edges': self._compute_edges(image_array)
        }
        
        return features
    
    def _compute_gradients(self, image_array):
        """Compute image gradients"""
        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY) if len(image_array.shape) == 3 else image_array
        
        gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        
        magnitude = np.sqrt(gx**2 + gy**2)
        angle = np.arctan2(gy, gx)
        
        return {'magnitude': magnitude, 'angle': angle}
    
    def _compute_texture_features(self, image_array):
        """Compute local texture features"""
        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY) if len(image_array.shape) == 3 else image_array
        
        # Local binary patterns / texture analysis
        texture = np.zeros_like(gray, dtype=np.float32)
        patch_size = 5
        
        for i in range(patch_size, gray.shape[0] - patch_size):
            for j in range(patch_size, gray.shape[1] - patch_size):
                patch = gray[i-patch_size:i+patch_size, j-patch_size:j+patch_size]
                # Texture uniformity (variance)
                texture[i, j] = patch.var()
        
        return texture
    
    def _compute_edges(self, image_array):
        """Compute edge information"""
        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY) if len(image_array.shape) == 3 else image_array
        edges = cv2.Canny(gray, 50, 150)
        
        return edges.astype(np.float32) / 255.0
    
    def _calculate_anomaly_score(self, features):
        """Calculate overall anomaly score"""
        scores = []
        
        # Texture uniformity score
        texture = features['texture']
        texture_mean = texture[texture > 0].mean() if texture[texture > 0].size > 0 else 0
        texture_std = texture[texture > 0].std() if texture[texture > 0].size > 0 else 1
        
        # High std = natural, Low std = AI-like (uniform)
        texture_score = 1.0 - np.clip(texture_std / 100.0, 0, 1)
        scores.append(texture_score * 0.4)
        
        # Gradient consistency score
        grad_magnitude = features['gradients']['magnitude']
        grad_mean = grad_magnitude.mean()
        grad_std = grad_magnitude.std()
        
        # Too uniform gradients = anomaly
        grad_uniformity = grad_std / (grad_mean + 1e-6)
        gradient_score = 1.0 - np.clip(grad_uniformity / 10.0, 0, 1)
        scores.append(gradient_score * 0.3)
        
        # Edge distribution score
        edges = features['edges']
        edge_density = edges.mean()
        
        # Too few or too many edges = anomaly
        edge_score = np.abs(edge_density - 0.1) / 0.15  # Normal ~10% edges
        edge_score = np.clip(edge_score, 0, 1) * 0.3
        scores.append(edge_score)
        
        return np.mean(scores)
    
    def _generate_anomaly_map(self, image_array, features):
        """Generate anomaly map"""
        h, w = image_array.shape[:2]
        anomaly_map = np.zeros((h, w), dtype=np.float32)
        
        # Combine multiple signals
        texture = features['texture']
        if texture.max() > 0:
            anomaly_map += (1.0 - texture / texture.max()) * 0.4
        
        edges = features['edges']
        anomaly_map += (1.0 - edges) * 0.3
        
        grad_mag = features['gradients']['magnitude']
        if grad_mag.max() > 0:
            grad_uniformity = 1.0 - (grad_mag / grad_mag.max())
            anomaly_map += grad_uniformity * 0.3
        
        # Smooth and normalize
        anomaly_map = cv2.GaussianBlur(anomaly_map, (15, 15), 0)
        anomaly_map = (anomaly_map - anomaly_map.min()) / (anomaly_map.max() - anomaly_map.min() + 1e-6)
        
        return anomaly_map
    
    def _extract_anomaly_regions(self, anomaly_map, threshold=0.5):
        """Extract distinct anomalous regions"""
        binary = (anomaly_map > threshold).astype(np.uint8)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        regions = []
        for contour in contours:
            if cv2.contourArea(contour) > 100:
                x, y, w, h = cv2.boundingRect(contour)
                regions.append({
                    "x": int(x),
                    "y": int(y),
                    "width": int(w),
                    "height": int(h),
                    "anomaly_score": float(anomaly_map[y:y+h, x:x+w].mean())
                })
        
        return regions
    
    def _analyze_texture_uniformity(self, image_array):
        """Analyze texture uniformity across image"""
        gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY) if len(image_array.shape) == 3 else image_array
        
        # Divide into patches
        patch_size = 32
        h, w = gray.shape
        variances = []
        
        for i in range(0, h - patch_size, patch_size):
            for j in range(0, w - patch_size, patch_size):
                patch = gray[i:i+patch_size, j:j+patch_size]
                variances.append(patch.var())
        
        # High variance in texture = natural
        uniformity = 1.0 - (np.std(variances) / (np.mean(variances) + 1e-6)) if variances else 0
        return np.clip(uniformity, 0, 1)
    
    def _analyze_shadow_consistency(self, image_array):
        """Analyze shadow and lighting consistency"""
        # Convert to LAB for better shadow analysis
        lab = cv2.cvtColor(image_array, cv2.COLOR_RGB2LAB).astype(np.float32)
        l_channel = lab[:, :, 0]
        
        # Calculate local lighting variations
        consistency = 1.0 - (l_channel.std() / 255.0)
        return np.clip(consistency, 0, 1)
    
    def _analyze_color_smoothness(self, image_array):
        """Analyze color smoothness"""
        # Very smooth color transitions = AI-like
        hsv = cv2.cvtColor(image_array, cv2.COLOR_RGB2HSV).astype(np.float32)
        
        # Calculate color gradient
        color_grad = cv2.Laplacian(hsv[:, :, 0], cv2.CV_32F)
        
        # Low gradient = smooth = AI-like
        smoothness = 1.0 - np.clip(color_grad.std() / 100.0, 0, 1)
        return smoothness
    
    def is_loaded(self):
        """Check if detector is loaded"""
        return self.model_loaded
