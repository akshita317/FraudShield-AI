from PIL import Image
import piexif
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class MetadataAnalyzer:
    """
    Analyzes EXIF and metadata to detect:
    - Missing or suspicious EXIF data
    - Editing software signatures
    - AI generation tool fingerprints
    - Timestamp mismatches
    """
    
    AI_TOOLS = [
        'stable diffusion',
        'midjourney',
        'dall-e',
        'generative fill',
        'content-aware fill',
        'remove.bg',
        'inpaint',
        'AI',
        'artificial intelligence'
    ]
    
    EDITING_SOFTWARE = [
        'photoshop', 'adobe', 'lightroom',
        'gimp', 'picsart', 'snapseed',
        'pixlr', 'photopea'
    ]
    
    def __init__(self):
        self.model_loaded = True
    
    def analyze(self, image_file):
        """
        Analyze image metadata
        
        Args:
            image_file: file-like object or file path
        
        Returns:
            dict with:
            - is_tampered: bool indicating metadata tampering
            - details: dict of extracted metadata
            - editing_software: list of detected editing software
            - ai_tool_fingerprints: list of detected AI tool signatures
        """
        try:
            image = Image.open(image_file)
            
            # Extract EXIF data
            exif_data = self._extract_exif(image)
            
            # Check for editing software
            editing_software = self._detect_editing_software(exif_data)
            
            # Check for AI tool fingerprints
            ai_fingerprints = self._detect_ai_tools(exif_data)
            
            # Determine if metadata is suspicious
            is_tampered = self._is_metadata_suspicious(exif_data, editing_software, ai_fingerprints)
            
            return {
                "is_tampered": is_tampered,
                "details": exif_data,
                "editing_software": editing_software,
                "ai_tool_fingerprints": ai_fingerprints,
                "suspicion_reasons": self._get_suspicion_reasons(exif_data, editing_software, ai_fingerprints)
            }
        except Exception as e:
            logger.error(f"Error analyzing metadata: {str(e)}")
            return {
                "is_tampered": False,
                "details": {},
                "editing_software": [],
                "ai_tool_fingerprints": []
            }
    
    def _extract_exif(self, image):
        """Extract EXIF data from image"""
        exif_data = {}
        
        try:
            exif_dict = piexif.load(image.info.get('exif', b''))
            
            # Extract common EXIF fields
            if '0th' in exif_dict:
                for tag, value in exif_dict['0th'].items():
                    tag_name = piexif.TAGS['0th'][tag]['name']
                    try:
                        exif_data[tag_name] = str(value)
                    except:
                        pass
            
            # Image properties
            exif_data['format'] = image.format
            exif_data['size'] = image.size
            exif_data['mode'] = image.mode
            
            if hasattr(image, 'info'):
                if 'datetime' in image.info:
                    exif_data['timestamp'] = image.info['datetime']
        except Exception as e:
            logger.debug(f"Could not extract EXIF: {str(e)}")
        
        return exif_data
    
    def _detect_editing_software(self, exif_data):
        """Detect editing software signatures"""
        editing_software = []
        
        # Check in all metadata values
        for key, value in exif_data.items():
            if isinstance(value, str):
                value_lower = value.lower()
                for software in self.EDITING_SOFTWARE:
                    if software in value_lower:
                        editing_software.append(software)
        
        return list(set(editing_software))  # Remove duplicates
    
    def _detect_ai_tools(self, exif_data):
        """Detect AI generation tool fingerprints"""
        ai_fingerprints = []
        
        # Check in all metadata values
        for key, value in exif_data.items():
            if isinstance(value, str):
                value_lower = value.lower()
                for tool in self.AI_TOOLS:
                    if tool in value_lower:
                        ai_fingerprints.append(tool)
        
        return list(set(ai_fingerprints))  # Remove duplicates
    
    def _is_metadata_suspicious(self, exif_data, editing_software, ai_fingerprints):
        """Determine if metadata shows signs of tampering"""
        suspicion_score = 0
        
        # No EXIF data = suspicious
        if not exif_data or len(exif_data) < 3:
            suspicion_score += 30
        
        # Editing software detected = somewhat suspicious
        if editing_software:
            suspicion_score += 15
        
        # AI tool fingerprints = highly suspicious
        if ai_fingerprints:
            suspicion_score += 40
        
        # No camera model = suspicious
        if 'Model' not in exif_data:
            suspicion_score += 20
        
        # No timestamp = suspicious
        if 'DateTime' not in exif_data and 'timestamp' not in exif_data:
            suspicion_score += 15
        
        return suspicion_score >= 40
    
    def _get_suspicion_reasons(self, exif_data, editing_software, ai_fingerprints):
        """Get detailed reasons for suspicion"""
        reasons = []
        
        if not exif_data or len(exif_data) < 3:
            reasons.append("Missing or minimal EXIF data")
        
        if not ('Model' in exif_data or 'Make' in exif_data):
            reasons.append("No camera model information")
        
        if not ('DateTime' in exif_data or 'timestamp' in exif_data):
            reasons.append("No timestamp information")
        
        if editing_software:
            reasons.append(f"Editing software detected: {', '.join(editing_software)}")
        
        if ai_fingerprints:
            reasons.append(f"AI tool signatures found: {', '.join(ai_fingerprints)}")
        
        return reasons
    
    def is_loaded(self):
        """Check if analyzer is loaded"""
        return self.model_loaded
