import os
import base64
import requests
import json
import cv2
import numpy as np
from PIL import Image
import io
from typing import Dict, List, Tuple, Any, Optional
import easyocr
import pytesseract

from app.config import (
    ANTHROPIC_API_KEY,
    VLM_PROVIDER, VLM_MODEL, VLM_MAX_TOKENS, VLM_TIMEOUT,
    OCR_ENGINE, OCR_LANGUAGES, TEMP_FILES_DIR, MAX_FILE_SIZE_MB
)

class VLMService:
    """Vision Language Model service for mobile UI automation"""
    
    def __init__(self):
        self.provider = VLM_PROVIDER
        self.model = VLM_MODEL
        self.ocr_reader = None
        self._initialize_ocr()
        self._ensure_temp_dir()
    
    def _initialize_ocr(self):
        """Initialize OCR engine"""
        try:
            if OCR_ENGINE == "easyocr":
                self.ocr_reader = easyocr.Reader(OCR_LANGUAGES)
            # Tesseract is used directly via pytesseract calls
        except Exception as e:
            print(f"OCR initialization warning: {e}")
    
    def _ensure_temp_dir(self):
        """Ensure temp directory exists"""
        os.makedirs(TEMP_FILES_DIR, exist_ok=True)
    
    def encode_image_base64(self, image_path: str) -> Tuple[str, str]:
        """Encode image to base64 string and detect media type, with compression if needed"""
        try:
            from PIL import Image as PILImage
            import io
            
            # First, check original file size
            original_size = os.path.getsize(image_path)
            max_size_bytes = 5 * 1024 * 1024  # 5MB limit for Anthropic API
            
            if original_size <= max_size_bytes:
                # Image is small enough, use as-is
                with open(image_path, "rb") as image_file:
                    image_data = image_file.read()
                    base64_data = base64.b64encode(image_data).decode('utf-8')
                
                # Detect media type from file extension
                if image_path.lower().endswith('.png'):
                    media_type = "image/png"
                elif image_path.lower().endswith(('.jpg', '.jpeg')):
                    media_type = "image/jpeg"
                else:
                    media_type = "image/png"  # Default to PNG
            else:
                # Image is too large, compress it
                print(f"📐 Image too large ({original_size/1024/1024:.1f}MB), compressing...")
                
                # Open and resize image
                with PILImage.open(image_path) as img:
                    # Convert to RGB if necessary (for JPEG compatibility)
                    if img.mode in ('RGBA', 'LA', 'P'):
                        img = img.convert('RGB')
                    
                    # Calculate new size to stay under limit
                    # Start with 75% of original size and adjust if needed
                    scale_factor = 0.75
                    quality = 85
                    
                    while True:
                        new_width = int(img.width * scale_factor)
                        new_height = int(img.height * scale_factor)
                        
                        # Resize image
                        resized_img = img.resize((new_width, new_height), PILImage.Resampling.LANCZOS)
                        
                        # Save to bytes buffer as JPEG (more efficient than PNG)
                        buffer = io.BytesIO()
                        resized_img.save(buffer, format='JPEG', quality=quality, optimize=True)
                        compressed_data = buffer.getvalue()
                        
                        # Check if it's small enough now
                        if len(compressed_data) <= max_size_bytes or scale_factor <= 0.3:
                            break
                        
                        # Reduce size further
                        scale_factor *= 0.8
                        quality = max(60, quality - 10)
                
                base64_data = base64.b64encode(compressed_data).decode('utf-8')
                media_type = "image/jpeg"  # Always JPEG for compressed images
                
                print(f"📊 Compressed to {len(compressed_data)/1024/1024:.1f}MB ({new_width}x{new_height})")
                
            return base64_data, media_type
            
        except Exception as e:
            raise Exception(f"Failed to encode image: {e}")
    
    
    def analyze_screenshot_anthropic(self, image_path: str, task_description: str) -> Dict[str, Any]:
        """Analyze screenshot using Anthropic Claude Vision"""
        if not ANTHROPIC_API_KEY:
            return {"error": "Anthropic API key not configured"}
        
        try:
            base64_image, media_type = self.encode_image_base64(image_path)
            
            headers = {
                "Content-Type": "application/json",
                "x-api-key": ANTHROPIC_API_KEY,
                "anthropic-version": "2023-06-01"
            }
            
            payload = {
                "model": self.model,
                "max_tokens": VLM_MAX_TOKENS,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": f"""Analyze this mobile app screenshot for UI automation task: {task_description}

Identify clickable elements, text fields, and their coordinates as percentages (0-100).
Provide actionable insights for mobile automation."""
                            },
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": media_type,
                                    "data": base64_image
                                }
                            }
                        ]
                    }
                ]
            }
            
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=payload,
                timeout=VLM_TIMEOUT
            )
            
            if response.status_code == 200:
                result = response.json()
                analysis = result['content'][0]['text']
                
                return {
                    "success": True,
                    "analysis": analysis,
                    "provider": "anthropic",
                    "model": "claude-3-sonnet"
                }
            else:
                return {
                    "success": False,
                    "error": f"Anthropic API error: {response.status_code}",
                    "details": response.text
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"Anthropic VLM analysis failed: {str(e)}"
            }
    
    def extract_text_ocr(self, image_path: str) -> Dict[str, Any]:
        """Extract text using OCR"""
        try:
            if OCR_ENGINE == "easyocr" and self.ocr_reader:
                results = self.ocr_reader.readtext(image_path)
                
                extracted_text = []
                for (bbox, text, confidence) in results:
                    if confidence > 0.5:  # Filter low confidence results
                        # Convert bbox to percentage coordinates
                        img = cv2.imread(image_path)
                        height, width = img.shape[:2]
                        
                        # Calculate center point as percentage
                        x_center = int((bbox[0][0] + bbox[2][0]) / 2 / width * 100)
                        y_center = int((bbox[0][1] + bbox[2][1]) / 2 / height * 100)
                        
                        extracted_text.append({
                            "text": text,
                            "confidence": confidence,
                            "coordinates": {"x": x_center, "y": y_center},
                            "bbox": bbox
                        })
                
                return {
                    "success": True,
                    "extracted_text": extracted_text,
                    "engine": "easyocr"
                }
            
            elif OCR_ENGINE == "tesseract":
                img = cv2.imread(image_path)
                text = pytesseract.image_to_string(img)
                
                return {
                    "success": True,
                    "extracted_text": [{"text": text, "confidence": 1.0}],
                    "engine": "tesseract"
                }
            
            else:
                return {
                    "success": False,
                    "error": "No OCR engine available"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"OCR extraction failed: {str(e)}"
            }
    
    def analyze_instagram_screen(self, image_path: str) -> Dict[str, Any]:
        """Specialized analysis for Instagram screens"""
        
        instagram_task = """Analyze this Instagram mobile app screenshot. Identify:

1. SCREEN TYPE: (home_feed, profile, camera, post_creation, stories, etc.)

2. ACTIONABLE ELEMENTS:
   - Post creation button (+ icon)
   - Camera button
   - Story creation area
   - Text input fields
   - Share/Post buttons
   - Navigation tabs

3. POSTING WORKFLOW:
   - If on home screen: locate post creation button
   - If in camera: identify capture/next buttons
   - If in post editor: find text field and share button

4. COORDINATES: Provide x,y percentages for each clickable element

5. CURRENT STATE: What step of the posting process is this?

Be specific about Instagram UI elements and posting workflow."""
        
        # Primary analysis with Anthropic Claude Vision only
        if ANTHROPIC_API_KEY:
            vlm_result = self.analyze_screenshot_anthropic(image_path, instagram_task)
        else:
            vlm_result = {"success": False, "error": "Anthropic API key not configured"}
        
        # Supplement with OCR
        ocr_result = self.extract_text_ocr(image_path)
        
        # Combine results
        combined_result = {
            "vlm_analysis": vlm_result,
            "ocr_text": ocr_result,
            "screen_type": "instagram",
            "analysis_timestamp": self._get_timestamp()
        }
        
        # Extract actionable insights
        if vlm_result.get("success"):
            combined_result["recommended_actions"] = self._extract_instagram_actions(vlm_result["analysis"])
        
        return combined_result
    
    def _extract_instagram_actions(self, analysis_text: str) -> List[Dict[str, Any]]:
        """Extract actionable steps from VLM analysis"""
        actions = []
        
        # Parse common Instagram actions from analysis
        if "post creation" in analysis_text.lower() or "+" in analysis_text:
            actions.append({
                "action": "tap_post_creation",
                "description": "Tap the post creation button (+)",
                "priority": 1
            })
        
        if "camera" in analysis_text.lower():
            actions.append({
                "action": "tap_camera",
                "description": "Open camera for photo/video",
                "priority": 2
            })
        
        if "text field" in analysis_text.lower() or "caption" in analysis_text.lower():
            actions.append({
                "action": "enter_text",
                "description": "Enter caption text",
                "priority": 3
            })
        
        if "share" in analysis_text.lower() or "post button" in analysis_text.lower():
            actions.append({
                "action": "tap_share",
                "description": "Share/post the content",
                "priority": 4
            })
        
        return actions
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_service_status(self) -> Dict[str, Any]:
        """Get VLM service status"""
        return {
            "provider": self.provider,
            "model": self.model,
            "anthropic_available": bool(ANTHROPIC_API_KEY),
            "ocr_engine": OCR_ENGINE,
            "ocr_available": self.ocr_reader is not None or OCR_ENGINE == "tesseract",
            "temp_dir": TEMP_FILES_DIR
        }

# Global VLM service instance
vlm_service = VLMService()

# Legacy function for backward compatibility
def analyze_image(image_url: str) -> str:
    """Legacy function - analyze image from URL or path"""
    try:
        if image_url.startswith(('http://', 'https://')):
            # Download image first
            response = requests.get(image_url)
            image_path = os.path.join(TEMP_FILES_DIR, "temp_image.jpg")
            with open(image_path, 'wb') as f:
                f.write(response.content)
        else:
            image_path = image_url
        
        result = vlm_service.analyze_instagram_screen(image_path)
        
        if result.get("vlm_analysis", {}).get("success"):
            return result["vlm_analysis"]["analysis"]
        else:
            return f"VLM analysis failed: {result.get('vlm_analysis', {}).get('error', 'Unknown error')}"
            
    except Exception as e:
        return f"Image analysis error: {str(e)}"