# automation/__init__.py
"""
Mobile automation package
Contains scripts and utilities for mobile device control
"""

from .scripts.basic_automation import basic_tap, basic_swipe, launch_app
from .scripts.vision_actions import analyze_and_act, find_element_by_text, smart_navigation

__all__ = [
    'basic_tap',
    'basic_swipe', 
    'launch_app',
    'analyze_and_act',
    'find_element_by_text',
    'smart_navigation'
]

# automation/scripts/basic_automation.py
"""
Basic mobile automation functions
Simple ADB-based actions without VLM integration
"""

import subprocess
import time
from typing import Dict, Any, Tuple

def basic_tap(x: int, y: int, device_id: str = None) -> Dict[str, Any]:
    """Basic tap action using ADB"""
    try:
        cmd = ["adb"]
        if device_id:
            cmd.extend(["-s", device_id])
        cmd.extend(["shell", "input", "tap", str(x), str(y)])
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        return {
            "success": result.returncode == 0,
            "command": " ".join(cmd),
            "output": result.stdout,
            "error": result.stderr if result.returncode != 0 else None
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def basic_swipe(start_x: int, start_y: int, end_x: int, end_y: int, 
                duration: int = 300, device_id: str = None) -> Dict[str, Any]:
    """Basic swipe action using ADB"""
    try:
        cmd = ["adb"]
        if device_id:
            cmd.extend(["-s", device_id])
        cmd.extend(["shell", "input", "swipe", str(start_x), str(start_y), 
                   str(end_x), str(end_y), str(duration)])
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        
        return {
            "success": result.returncode == 0,
            "command": " ".join(cmd),
            "output": result.stdout,
            "error": result.stderr if result.returncode != 0 else None
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def launch_app(package_name: str, activity: str = None, device_id: str = None) -> Dict[str, Any]:
    """Launch app using ADB"""
    try:
        cmd = ["adb"]
        if device_id:
            cmd.extend(["-s", device_id])
        
        if activity:
            cmd.extend(["shell", "am", "start", "-n", f"{package_name}/{activity}"])
        else:
            cmd.extend(["shell", "monkey", "-p", package_name, "-c", "android.intent.category.LAUNCHER", "1"])
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
        
        return {
            "success": result.returncode == 0,
            "command": " ".join(cmd),
            "package": package_name,
            "output": result.stdout,
            "error": result.stderr if result.returncode != 0 else None
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

# automation/scripts/vision_actions.py
"""
VLM-powered automation actions
Combines computer vision with mobile automation
"""

import time
from typing import Dict, Any, List, Optional
from app.services.vlm_service import vlm_service
from app.services.mobile_automation import mobile_automation

def analyze_and_act(screenshot_path: str, goal: str) -> Dict[str, Any]:
    """Analyze screenshot and determine next action"""
    try:
        # Analyze the screenshot
        analysis = vlm_service.analyze_instagram_screen(screenshot_path)
        
        if not analysis.get("vlm_analysis", {}).get("success"):
            return {
                "success": False,
                "error": "VLM analysis failed",
                "details": analysis
            }
        
        # Extract recommended actions
        recommended_actions = analysis.get("recommended_actions", [])
        
        if not recommended_actions:
            return {
                "success": False,
                "error": "No actionable elements found"
            }
        
        # Execute the highest priority action
        action = recommended_actions[0]
        action_type = action.get("action")
        
        if action_type == "tap_post_creation":
            result = mobile_automation.tap_coordinates(50, 90, is_percentage=True)
        elif action_type == "enter_text":
            # This would need the actual text content
            result = {"success": False, "error": "Text content needed"}
        elif action_type == "tap_share":
            result = mobile_automation.tap_coordinates(80, 10, is_percentage=True)
        else:
            result = {"success": False, "error": f"Unknown action: {action_type}"}
        
        return {
            "success": result.get("success", False),
            "action_taken": action_type,
            "analysis": analysis,
            "execution_result": result
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Vision action failed: {str(e)}"
        }

def find_element_by_text(screenshot_path: str, target_text: str) -> Dict[str, Any]:
    """Find UI element by text content using OCR"""
    try:
        # Extract text with OCR
        ocr_result = vlm_service.extract_text_ocr(screenshot_path)
        
        if not ocr_result.get("success"):
            return {
                "success": False,
                "error": "OCR extraction failed"
            }
        
        # Search for target text
        extracted_texts = ocr_result.get("extracted_text", [])
        matches = []
        
        for text_item in extracted_texts:
            text = text_item.get("text", "").lower()
            target_lower = target_text.lower()
            
            if target_lower in text or text in target_lower:
                matches.append({
                    "text": text_item.get("text"),
                    "coordinates": text_item.get("coordinates"),
                    "confidence": text_item.get("confidence", 0)
                })
        
        return {
            "success": len(matches) > 0,
            "matches": matches,
            "target_text": target_text,
            "total_text_items": len(extracted_texts)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Text search failed: {str(e)}"
        }

def smart_navigation(current_screen: str, target_screen: str, app: str = "instagram") -> Dict[str, Any]:
    """Navigate between app screens using VLM guidance"""
    try:
        navigation_prompt = f"""
        Current screen: {current_screen}
        Target screen: {target_screen}
        App: {app}
        
        Provide navigation steps to reach the target screen.
        """
        
        # Take screenshot and analyze
        screenshot_result = mobile_automation.take_screenshot()
        if not screenshot_result["success"]:
            return {
                "success": False,
                "error": "Could not take screenshot for navigation"
            }
        
        # Use VLM to determine navigation steps
        if vlm_service.provider == "openai":
            analysis = vlm_service.analyze_screenshot_openai(
                screenshot_result["screenshot_path"], 
                navigation_prompt
            )
        else:
            analysis = vlm_service.analyze_screenshot_anthropic(
                screenshot_result["screenshot_path"], 
                navigation_prompt
            )
        
        return {
            "success": analysis.get("success", False),
            "navigation_guidance": analysis.get("analysis") if analysis.get("success") else None,
            "current_screen": current_screen,
            "target_screen": target_screen,
            "screenshot": screenshot_result["screenshot_path"]
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Smart navigation failed: {str(e)}"
        }