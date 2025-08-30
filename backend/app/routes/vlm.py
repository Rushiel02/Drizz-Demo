from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel
from app.services.vlm_service import vlm_service, analyze_image
from app.services.mobile_automation_direct import mobile_automation, start_automation_workflow
from typing import Optional, Dict, Any
import os
import shutil

router = APIRouter()

class ImageAnalysisRequest(BaseModel):
    image_url: str
    task_description: str = "General UI analysis"

class ScreenshotAnalysisRequest(BaseModel):
    task_description: str = "Instagram posting workflow"

class MobileActionRequest(BaseModel):
    action_type: str  # tap, text, swipe, launch_instagram
    x: Optional[float] = None
    y: Optional[float] = None
    text: Optional[str] = None
    end_x: Optional[float] = None
    end_y: Optional[float] = None

@router.get("/test-device")
def test_device_simple():
    """Simple device connection test endpoint"""
    try:
        device_status = mobile_automation.check_device_connection()
        return {
            "device_connected": device_status["connected"],
            "device_list": device_status.get("devices", []),
            "adb_output": device_status.get("adb_output", ""),
            "timestamp": "2025-01-25T00:24:00Z"
        }
    except Exception as e:
        return {
            "device_connected": False,
            "error": str(e),
            "timestamp": "2025-01-25T00:24:00Z"
        }

@router.get("/status")
def vlm_status():
    """Get detailed VLM service status"""
    try:
        vlm_status = vlm_service.get_service_status()
        automation_status = mobile_automation.get_automation_status()
        
        return {
            "status": "VLM service ready",
            "vlm_service": vlm_status,
            "mobile_automation": automation_status,
            "capabilities": [
                "Screenshot analysis",
                "UI element detection", 
                "OCR text extraction",
                "Instagram automation",
                "Mobile device control"
            ]
        }
    except Exception as e:
        return {
            "status": "VLM service error",
            "error": str(e)
        }

@router.post("/analyze-image")
async def analyze_image_upload(file: UploadFile = File(...), task: str = "General UI analysis"):
    """Analyze uploaded image with VLM"""
    try:
        # Validate file size
        file_size = 0
        content = await file.read()
        file_size = len(content)
        
        if file_size > 10 * 1024 * 1024:  # 10MB limit
            raise HTTPException(status_code=413, detail="File too large. Max 10MB allowed.")
        
        # Save uploaded file
        from app.config import TEMP_FILES_DIR
        temp_path = os.path.join(TEMP_FILES_DIR, f"upload_{file.filename}")
        with open(temp_path, "wb") as buffer:
            buffer.write(content)
        
        # Analyze with VLM (Anthropic Claude Vision only)
        if "instagram" in task.lower():
            result = vlm_service.analyze_instagram_screen(temp_path)
        else:
            # Use Anthropic Claude Vision for general analysis
            result = vlm_service.analyze_screenshot_anthropic(temp_path, task)
        
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return {
            "success": True,
            "analysis": result,
            "task": task,
            "filename": file.filename,
            "file_size_mb": round(file_size / (1024*1024), 2)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Image analysis failed: {str(e)}")

@router.post("/analyze")
def analyze_image_from_url(request: ImageAnalysisRequest):
    """Analyze image from URL - Legacy endpoint"""
    try:
        # Use legacy function for URL analysis
        result = analyze_image(request.image_url)
        
        return {
            "success": True,
            "analysis": result,
            "image_url": request.image_url,
            "task": request.task_description
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"URL analysis failed: {str(e)}")

@router.post("/screenshot")
def take_device_screenshot(request: ScreenshotAnalysisRequest):
    """Take screenshot of connected mobile device and analyze"""
    try:
        print(f"📸 Screenshot request received: {request.task_description}")
        
        # Check device connection first
        device_status = mobile_automation.check_device_connection()
        print(f"🔗 Device status check: {device_status}")
        
        if not device_status["connected"]:
            print(f"❌ Device not connected, returning error")
            return {
                "success": False,
                "error": "No mobile device connected",
                "details": {
                    "device_status": device_status,
                    "solution": "Connect Android device with USB debugging enabled",
                    "adb_command": "Run 'adb devices' to check connection"
                },
                "task": request.task_description
            }
        
        print(f"✅ Device connected! Taking screenshot...")
        # Take screenshot
        screenshot_result = mobile_automation.take_screenshot()
        print(f"📱 Screenshot result: {screenshot_result}")
        
        if not screenshot_result["success"]:
            print(f"❌ Screenshot failed: {screenshot_result.get('error')}")
            return {
                "success": False,
                "error": f"Screenshot failed: {screenshot_result['error']}",
                "details": screenshot_result,
                "task": request.task_description
            }
        
        print(f"🖼️ Screenshot taken successfully at: {screenshot_result['screenshot_path']}")
        
        # Analyze screenshot if VLM is available
        try:
            print(f"🔍 Starting VLM analysis...")
            analysis_result = vlm_service.analyze_instagram_screen(screenshot_result["screenshot_path"])
            print(f"📊 VLM analysis complete: {analysis_result.get('success', False)}")
        except Exception as vlm_error:
            print(f"⚠️ VLM analysis failed: {str(vlm_error)}")
            analysis_result = {
                "success": False,
                "error": f"VLM analysis failed: {str(vlm_error)}",
                "note": "Screenshot taken successfully but analysis requires valid API keys"
            }
        
        # Add image URL for frontend display
        screenshot_filename = os.path.basename(screenshot_result["screenshot_path"])
        image_url = f"/screenshots/{screenshot_filename}"
        print(f"🌐 Generated image URL: {image_url}")
        
        # Add URL to screenshot result
        screenshot_result["image_url"] = image_url
        
        print(f"✅ Returning successful response with image URL")
        return {
            "success": True,
            "screenshot": screenshot_result,
            "analysis": analysis_result,
            "task": request.task_description
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Screenshot analysis failed: {str(e)}",
            "task": request.task_description
        }

@router.post("/mobile-action")
def execute_mobile_action(request: MobileActionRequest):
    """Execute specific mobile action (tap, swipe, text input)"""
    try:
        if request.action_type == "tap" and request.x is not None and request.y is not None:
            result = mobile_automation.tap_coordinates(request.x, request.y, is_percentage=True)
        elif request.action_type == "text" and request.text:
            result = mobile_automation.enter_text(request.text)
        elif request.action_type == "swipe" and all(coord is not None for coord in [request.x, request.y, request.end_x, request.end_y]):
            result = mobile_automation.swipe(request.x, request.y, request.end_x, request.end_y, is_percentage=True)
        elif request.action_type == "launch_instagram":
            result = mobile_automation.launch_instagram()
        else:
            raise HTTPException(status_code=400, detail="Invalid action type or missing parameters")
        
        return {
            "success": result["success"],
            "action_type": request.action_type,
            "result": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Mobile action failed: {str(e)}")

@router.post("/instagram-post")
def start_instagram_posting(content: str):
    """Start complete Instagram posting workflow"""
    try:
        result = start_automation_workflow(content, "instagram")
        
        return {
            "success": result["success"],
            "workflow_result": result,
            "message": "Instagram posting completed" if result["success"] else "Instagram posting failed"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Instagram workflow failed: {str(e)}")

@router.get("/device-status")
def get_device_status():
    """Get mobile device connection and app status"""
    try:
        status = mobile_automation.get_automation_status()
        
        return {
            "device_status": status,
            "recommendations": {
                "device_connection": "Connect Android device with USB debugging enabled" if not status["device_connected"] else "Device connected ✅",
                "instagram_app": "Launch Instagram app on device" if not status["instagram_running"] else "Instagram running ✅",
                "vlm_service": "Configure Anthropic API key for vision analysis" if not status["vlm_service_available"]["anthropic_available"] else "VLM ready ✅"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Device status check failed: {str(e)}")

@router.get("/ocr-text")
def extract_text_from_screenshot():
    """Extract text from current screenshot using OCR"""
    try:
        # Check device connection first
        device_status = mobile_automation.check_device_connection()
        if not device_status["connected"]:
            return {
                "success": False,
                "error": "No mobile device connected",
                "details": {
                    "device_status": device_status,
                    "solution": "Connect Android device with USB debugging enabled"
                }
            }
        
        if not mobile_automation.current_screenshot:
            # Take new screenshot if none exists
            screenshot_result = mobile_automation.take_screenshot()
            if not screenshot_result["success"]:
                return {
                    "success": False,
                    "error": "Could not take screenshot for OCR",
                    "details": screenshot_result
                }
        
        # Extract text using OCR
        ocr_result = vlm_service.extract_text_ocr(mobile_automation.current_screenshot)
        
        return {
            "success": ocr_result["success"],
            "extracted_text": ocr_result.get("extracted_text", []),
            "ocr_engine": ocr_result.get("engine", "unknown"),
            "screenshot_path": mobile_automation.current_screenshot
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"OCR extraction failed: {str(e)}"
        }

@router.get("/supported-platforms")
def get_supported_platforms():
    """Get list of supported social media platforms for VLM automation"""
    return {
        "supported_platforms": {
            "instagram": {
                "status": "fully_implemented",
                "capabilities": ["post_creation", "text_posting", "image_posting", "story_posting"],
                "requirements": ["mobile_device", "vlm_service", "adb_connection"],
                "workflow_steps": ["launch_app", "navigate_to_post", "add_content", "add_caption", "publish"]
            },
            "twitter": {
                "status": "planned",
                "capabilities": ["text_posting", "image_posting", "thread_creation"],
                "requirements": ["mobile_device", "vlm_service"]
            },
            "linkedin": {
                "status": "planned", 
                "capabilities": ["text_posting", "article_posting", "professional_updates"],
                "requirements": ["mobile_device", "vlm_service"]
            },
            "facebook": {
                "status": "planned",
                "capabilities": ["post_creation", "image_posting", "status_updates"],
                "requirements": ["mobile_device", "vlm_service"]
            }
        },
        "current_focus": "instagram",
        "next_implementation": "twitter",
        "vlm_features": [
            "UI element detection",
            "Text field identification", 
            "Button location mapping",
            "Screen state recognition",
            "Workflow step guidance"
        ]
    }

@router.get("/automation-capabilities")  
def get_automation_capabilities():
    """Get detailed automation capabilities and requirements"""
    return {
        "mobile_automation": {
            "supported_actions": [
                "tap_coordinates",
                "text_input",
                "swipe_gestures", 
                "app_launch",
                "screenshot_capture"
            ],
            "requirements": {
                "hardware": "Android device with USB debugging",
                "software": "ADB (Android Debug Bridge)",
                "permissions": "Developer options enabled"
            }
        },
        "vlm_analysis": {
            "supported_models": [
                "OpenAI GPT-4 Vision",
                "Anthropic Claude Vision",
                "Hugging Face Vision Models"
            ],
            "analysis_types": [
                "UI element detection",
                "Text extraction (OCR)",
                "Screen state identification",
                "Action recommendation"
            ]
        },
        "integration_workflow": {
            "step_1": "Take screenshot of mobile device",
            "step_2": "Analyze with VLM to identify UI elements",
            "step_3": "Extract actionable coordinates and text",
            "step_4": "Execute mobile actions based on analysis",
            "step_5": "Verify action success with new screenshot"
        },
        "setup_guide": {
            "mobile_setup": "Enable developer options and USB debugging on Android device",
            "api_keys": "Configure OpenAI or Anthropic API key for VLM",
            "adb_setup": "Install Android SDK platform tools for ADB",
            "testing": "Test device connection with 'adb devices' command"
        }
    }
