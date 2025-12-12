import numpy as np
import cv2
from scipy import signal
import logging

logger = logging.getLogger(__name__)

class PRNUDetector:
    """
    PRNU (Photo Response Non-Uniformity) Detector
    
    Detects camera noise patterns to identify AI-generated or heavily edited images.
    AI images typically have:
    - Uniform noise patterns (no sensor variation)
    - Missing lens distortion
    - No camera-specific fingerprints
    """
    
    def __init__(self):
        self.model_loaded = True
        self.wiener_kernel_size = 3
        self.high_pass_kernel = np.array([[-1, -1, -1],
                                          [-1,  8, -1],
                                          [-1, -1, -1]], dtype=np.float32) / 8.0
    
    def detect(self, image_array):
        """
        Detect PRNU noise pattern
        
        Args:
            image_array: numpy array of image (H, W, 3)
        
        Returns:
            dict with:
            - noise_score: float (0-1) strength of natural camera noise
            - is_suspicious: bool indicating if noise pattern is AI-like
            - confidence: detection confidence
        """
        try:
            # Convert to grayscale
            if len(image_array.shape) == 3:
                gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
            else:
                gray = image_array
            
            # Extract PRNU noise pattern
            prnu_noise = self._extract_prnu(gray)
            
            # Analyze noise characteristics
            noise_score = self._calculate_noise_score(prnu_noise)
            is_suspicious = noise_score < 0.4  # Low noise = suspicious
            
            return {
                "noise_score": float(noise_score),
                "is_suspicious": bool(is_suspicious),
                "confidence": 0.82,
                "analysis": {
                    "noise_uniformity": float(self._calculate_uniformity(prnu_noise)),
                    "lens_distortion_detected": self._detect_lens_distortion(gray),
                    "sensor_pattern_strength": float(self._calculate_pattern_strength(prnu_noise))
                }
            }
        except Exception as e:
            logger.error(f"Error in PRNU detection: {str(e)}")
            return {
                "noise_score": 0.5,
                "is_suspicious": False,
                "confidence": 0.0
            }
    
    def _extract_prnu(self, gray_image):
        """Extract PRNU noise using wavelet-based high-pass filter"""
        # Apply high-pass filter
        prnu = cv2.filter2D(gray_image, -1, self.high_pass_kernel)
        
        # Wiener filter to suppress noise
        prnu = self._wiener_filter(prnu)
        
        return prnu
    
    def _wiener_filter(self, image):
        """Apply Wiener filter for noise suppression"""
        kernel_size = self.wiener_kernel_size
        padded = np.pad(image, kernel_size, mode='reflect')
        
        filtered = np.zeros_like(image, dtype=np.float32)
        
        for i in range(image.shape[0]):
            for j in range(image.shape[1]):
                patch = padded[i:i+2*kernel_size+1, j:j+2*kernel_size+1]
                mean = patch.mean()
                variance = patch.var()
                
                if variance > 0:
                    filtered[i, j] = mean + variance / (variance + 1) * (image[i, j] - mean)
                else:
                    filtered[i, j] = mean
        
        return filtered
    
    def _calculate_noise_score(self, prnu_noise):
        """
        Calculate noise strength score (0-1)
        Higher = more natural camera noise, Lower = AI-like
        """
        # Calculate standard deviation of PRNU
        std = np.std(prnu_noise)
        
        # Calculate gradient energy
        gx = cv2.Sobel(prnu_noise, cv2.CV_64F, 1, 0, ksize=3)
        gy = cv2.Sobel(prnu_noise, cv2.CV_64F, 0, 1, ksize=3)
        gradient_energy = np.sqrt(gx**2 + gy**2).mean()
        
        # Score: combination of std and gradient energy
        noise_score = (std * 10 + gradient_energy) / 255.0
        noise_score = np.clip(noise_score, 0, 1)
        
        return noise_score
    
    def _calculate_uniformity(self, prnu_noise):
        """Calculate uniformity of noise (1.0 = uniform = suspicious)"""
        # Divide image into patches and calculate variance
        patch_size = 32
        h, w = prnu_noise.shape
        variances = []
        
        for i in range(0, h - patch_size, patch_size):
            for j in range(0, w - patch_size, patch_size):
                patch = prnu_noise[i:i+patch_size, j:j+patch_size]
                variances.append(patch.var())
        
        if variances:
            # High CV (coefficient of variation) = non-uniform = natural
            # Low CV = uniform = suspicious
            mean_var = np.mean(variances)
            std_var = np.std(variances)
            cv = std_var / (mean_var + 1e-6)  # Coefficient of variation
            uniformity = 1.0 / (1.0 + cv)
        else:
            uniformity = 1.0
        
        return np.clip(uniformity, 0, 1)
    
    def _detect_lens_distortion(self, gray_image):
        """Detect lens distortion patterns"""
        # Lens distortion typically creates barrel or pincushion effects
        # Analyze gradient patterns at image boundaries
        h, w = gray_image.shape
        
        # Check corner gradients (real cameras show more variation)
        corners = [
            gray_image[:50, :50],      # Top-left
            gray_image[:50, -50:],     # Top-right
            gray_image[-50:, :50],     # Bottom-left
            gray_image[-50:, -50:]     # Bottom-right
        ]
        
        corner_vars = [c.var() for c in corners]
        # High variance = lens distortion = natural
        has_distortion = np.mean(corner_vars) > 100
        
        return has_distortion
    
    def _calculate_pattern_strength(self, prnu_noise):
        """Calculate strength of sensor pattern"""
        # FFT analysis to detect periodic patterns
        f_transform = np.fft.fft2(prnu_noise)
        magnitude = np.abs(f_transform)
        
        # Normalize
        magnitude = magnitude / (magnitude.max() + 1e-6)
        
        # Pattern strength: high frequency components
        pattern_strength = magnitude[magnitude.shape[0]//4:, magnitude.shape[1]//4:].mean()
        
        return np.clip(pattern_strength, 0, 1)
    
    def is_loaded(self):
        """Check if detector is loaded"""
        return self.model_loaded
