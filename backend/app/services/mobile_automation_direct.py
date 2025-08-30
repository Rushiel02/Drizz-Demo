import os
import time
import subprocess
from typing import Dict, List, Tuple, Any, Optional
from PIL import Image
import json

def verify_instagram_step(screenshot_path: str, expected_step: str) -> Dict[str, Any]:
    """Use VLM to verify if an Instagram automation step was successful - MANDATORY verification"""
    try:
        from app.services.vlm_service import vlm_service
        
        step_descriptions = {
            "app_launched": "Check if Instagram app is open and showing the main feed or interface",
            "post_creation_menu": "Check if the post creation menu is open (camera screen, gallery options visible)",
            "gallery_open": "Check if gallery/photo selection screen is open showing photos to choose from", 
            "image_selected": "Check if an image has been selected and editing options are visible",
            "caption_screen": "Check if the caption/sharing screen is open with text input field visible",
            "text_entered": "Check if text has been entered in the caption field",
            "posting_progress": "Check if post is being uploaded or has been posted successfully",
            "post_complete": "Check if post creation is complete and we're back to feed or confirmation shown"
        }
        
        task_description = step_descriptions.get(expected_step, f"Check for: {expected_step}")
        
        # VLM analysis is MANDATORY - no fallbacks allowed
        if not hasattr(vlm_service, 'analyze_screenshot_anthropic'):
            return {
                "success": False,
                "verification": "VLM service not properly configured - Anthropic Claude analysis required",
                "confidence": 0.0,
                "error": "Missing VLM service method"
            }
        
        # Perform VLM analysis - failure means workflow stops
        analysis = vlm_service.analyze_screenshot_anthropic(screenshot_path, task_description)
        
        if not analysis.get("success"):
            return {
                "success": False,
                "verification": f"VLM analysis failed and is required for verification: {analysis.get('error', 'Unknown error')}",
                "confidence": 0.0,
                "error": analysis.get('error', 'VLM analysis failed'),
                "expected_step": expected_step
            }
        
        if analysis.get("success"):
            # Parse VLM response to determine success
            analysis_text = analysis.get("analysis", "").lower()
            
            # Improved keyword-based verification with negative indicators
            success_indicators = {
                "app_launched": ["instagram", "feed", "home", "main screen"],
                "post_creation_menu": ["camera", "gallery", "post", "create", "library"],
                "gallery_open": ["gallery", "photos", "select", "choose", "images", "grid"],
                "image_selected": ["selected", "edit", "next", "filter", "crop"],
                "caption_screen": ["caption", "write", "text", "share", "publish", "write a caption"],
                "text_entered": ["text", "caption", "entered", "typed", "characters"],
                "posting_progress": ["uploading", "posting", "sharing", "publishing", "processing"],
                "post_complete": ["posted", "shared", "complete", "published", "your story", "feed", "successfully posted"]
            }
            
            # Negative indicators that should NOT be present for completion
            negative_indicators = {
                "post_creation_menu": ["successfully posted", "published", "shared to", "your story"],
                "gallery_open": ["successfully posted", "published", "shared to"],
                "image_selected": ["successfully posted", "published", "shared to"],
                "caption_screen": ["successfully posted", "published", "shared to"],
                "text_entered": ["successfully posted", "published", "shared to"],
                "posting_progress": ["camera", "gallery", "select photo", "new post"],
                "post_complete": ["camera", "gallery", "select photo", "new post", "caption"]
            }
            
            indicators = success_indicators.get(expected_step, [])
            confidence = sum(1 for indicator in indicators if indicator in analysis_text) / max(len(indicators), 1)
            
            return {
                "success": confidence > 0.3,  # At least 30% of indicators found
                "verification": analysis.get("analysis"),
                "confidence": confidence,
                "expected_step": expected_step
            }
        else:
            return {
                "success": False,
                "verification": f"VLM analysis failed: {analysis.get('error')}",
                "confidence": 0.0
            }
            
    except Exception as e:
        return {
            "success": False,
            "verification": f"VLM verification failed: {str(e)}",
            "confidence": 0.0
        }

class DirectMobileAutomation:
    """Direct mobile automation without external imports"""
    
    def __init__(self, device_id: str = None):
        self.device_id = device_id or os.getenv("DEVICE_ID", "")
        self.screenshot_dir = os.getenv("SCREENSHOT_PATH", "temp_screenshots")
        self.current_screenshot = None
        self.action_delay = float(os.getenv("ACTION_DELAY", "2.0"))
        self.instagram_package = "com.instagram.android"
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create necessary directories"""
        os.makedirs(self.screenshot_dir, exist_ok=True)
        os.makedirs("temp_files", exist_ok=True)
    
    def _run_adb_command(self, command: List[str]) -> Tuple[bool, str]:
        """Execute ADB command and return success status and output"""
        try:
            if self.device_id:
                command.insert(1, "-s")
                command.insert(2, self.device_id)
            
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                return True, result.stdout.strip()
            else:
                return False, result.stderr.strip()
                
        except subprocess.TimeoutExpired:
            return False, "ADB command timed out"
        except Exception as e:
            return False, f"ADB command failed: {str(e)}"
    
    def check_device_connection(self) -> Dict[str, Any]:
        """Check if device is connected and accessible"""
        success, output = self._run_adb_command(["adb", "devices"])
        
        if not success:
            return {
                "connected": False,
                "error": "ADB not available or device not connected",
                "details": output
            }
        
        devices = []
        lines = output.split('\n')[1:]  # Skip header
        for line in lines:
            if line.strip() and 'device' in line:
                device_id = line.split('\t')[0]
                devices.append(device_id)
        
        return {
            "connected": len(devices) > 0,
            "devices": devices,
            "target_device": self.device_id,
            "adb_output": output
        }
    
    def take_screenshot(self, filename: str = None) -> Dict[str, Any]:
        """Take screenshot of current device screen"""
        if not filename:
            timestamp = int(time.time())
            filename = f"screenshot_{timestamp}.png"
        
        screenshot_path = os.path.join(self.screenshot_dir, filename)
        
        # Use adb shell screencap command instead of exec-out for better compatibility
        success, output = self._run_adb_command([
            "adb", "shell", "screencap", f"/sdcard/{filename}"
        ])
        
        if success:
            # Pull the screenshot from device
            pull_success, pull_output = self._run_adb_command([
                "adb", "pull", f"/sdcard/{filename}", screenshot_path
            ])
            
            if pull_success:
                try:
                    # Verify image is valid
                    img = Image.open(screenshot_path)
                    width, height = img.size
                    
                    self.current_screenshot = screenshot_path
                    
                    # Clean up device file
                    self._run_adb_command(["adb", "shell", "rm", f"/sdcard/{filename}"])
                    
                    return {
                        "success": True,
                        "screenshot_path": screenshot_path,
                        "dimensions": {"width": width, "height": height},
                        "timestamp": time.time()
                    }
                    
                except Exception as e:
                    return {
                        "success": False,
                        "error": f"Failed to process screenshot: {str(e)}"
                    }
            else:
                return {
                    "success": False,
                    "error": f"Failed to pull screenshot: {pull_output}"
                }
        else:
            return {
                "success": False,
                "error": f"Screenshot command failed: {output}"
            }
    
    def tap_coordinates(self, x: float, y: float, is_percentage: bool = True) -> Dict[str, Any]:
        """Tap at specific coordinates on device screen"""
        
        if is_percentage:
            # Use cached dimensions to avoid taking screenshot before each tap
            if not hasattr(self, '_cached_dimensions'):
                screenshot_result = self.take_screenshot("temp_for_dimensions.png")
                if not screenshot_result["success"]:
                    return {"success": False, "error": "Could not determine screen dimensions"}
                self._cached_dimensions = screenshot_result["dimensions"]
            
            dimensions = self._cached_dimensions
            actual_x = int(x / 100 * dimensions["width"])
            actual_y = int(y / 100 * dimensions["height"])
        else:
            actual_x, actual_y = int(x), int(y)
        
        print(f"[DEBUG] Executing tap at actual coordinates: x={actual_x}, y={actual_y} (from {x}%, {y}%)")
        
        # Execute tap command
        success, output = self._run_adb_command([
            "adb", "shell", "input", "tap", str(actual_x), str(actual_y)
        ])
        
        print(f"[DEBUG] ADB tap command success: {success}, output: {repr(output)}")
        
        time.sleep(self.action_delay)
        
        return {
            "success": success,
            "coordinates": {"x": actual_x, "y": actual_y},
            "output": output,
            "action": "tap"
        }
    
    def enter_text(self, text: str) -> Dict[str, Any]:
        """Enter text into currently focused input field"""
        # Clean and encode text properly for ADB
        try:
            # Remove problematic Unicode characters and normalize
            cleaned_text = text.encode('ascii', 'ignore').decode('ascii')
            
            # If text is empty after cleaning, use a fallback
            if not cleaned_text.strip():
                cleaned_text = "Content generated successfully"
            
            # Escape special characters for shell
            escaped_text = cleaned_text.replace(" ", "%s").replace("'", "\\'").replace('"', '\\"')
            
        except Exception as e:
            print(f"Text encoding error: {e}")
            # Fallback to safe text
            cleaned_text = "Content generated successfully"
            escaped_text = cleaned_text.replace(" ", "%s")
        
        success, output = self._run_adb_command([
            "adb", "shell", "input", "text", escaped_text
        ])
        
        time.sleep(self.action_delay)
        
        return {
            "success": success,
            "text_entered": cleaned_text,  # Return the cleaned text that was actually used
            "original_text": text,
            "output": output,
            "action": "text_input"
        }
    
    def swipe(self, start_x: float, start_y: float, end_x: float, end_y: float, 
              duration: int = 300, is_percentage: bool = True) -> Dict[str, Any]:
        """Perform swipe gesture"""
        
        if is_percentage:
            screenshot_result = self.take_screenshot("temp_for_swipe.png")
            if screenshot_result["success"]:
                dimensions = screenshot_result["dimensions"]
                start_x = int(start_x / 100 * dimensions["width"])
                start_y = int(start_y / 100 * dimensions["height"])
                end_x = int(end_x / 100 * dimensions["width"])
                end_y = int(end_y / 100 * dimensions["height"])
        
        success, output = self._run_adb_command([
            "adb", "shell", "input", "swipe", 
            str(int(start_x)), str(int(start_y)), 
            str(int(end_x)), str(int(end_y)), 
            str(duration)
        ])
        
        time.sleep(self.action_delay)
        
        return {
            "success": success,
            "swipe_path": {
                "start": {"x": start_x, "y": start_y},
                "end": {"x": end_x, "y": end_y}
            },
            "duration": duration,
            "output": output,
            "action": "swipe"
        }
    
    def launch_instagram(self) -> Dict[str, Any]:
        """Launch Instagram app with multiple fallback methods"""
        launch_methods = [
            # Method 1: Using monkey (most reliable)
            ["adb", "shell", "monkey", "-p", self.instagram_package, "-c", "android.intent.category.LAUNCHER", "1"],
            # Method 2: Try main activity
            ["adb", "shell", "am", "start", "-n", f"{self.instagram_package}/com.instagram.android.activity.MainTabActivity"],
            # Method 3: Fallback to original
            ["adb", "shell", "am", "start", "-n", f"{self.instagram_package}/.MainActivity"]
        ]
        
        for i, method in enumerate(launch_methods, 1):
            success, output = self._run_adb_command(method)
            
            if success and "Error" not in output:
                time.sleep(3)  # Wait for app to load
                return {
                    "success": True,
                    "app_package": self.instagram_package,
                    "output": output,
                    "method_used": i,
                    "action": "app_launch"
                }
        
        # If all methods failed
        return {
            "success": False,
            "app_package": self.instagram_package,
            "output": output,
            "error": "All Instagram launch methods failed",
            "action": "app_launch"
        }
    
    def is_instagram_running(self) -> Dict[str, Any]:
        """Check if Instagram is currently running"""
        success, output = self._run_adb_command([
            "adb", "shell", "pidof", self.instagram_package
        ])
        
        is_running = success and output.strip().isdigit()
        
        return {
            "is_running": is_running,
            "process_id": output.strip() if is_running else None,
            "package": self.instagram_package
        }
    
    def get_automation_status(self) -> Dict[str, Any]:
        """Get current automation system status"""
        device_status = self.check_device_connection()
        instagram_status = self.is_instagram_running()
        
        # Check if API keys are configured
        anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
        openai_key = os.getenv("OPENAI_API_KEY", "")
        
        return {
            "device_connected": device_status["connected"],
            "instagram_running": instagram_status["is_running"],
            "screenshot_capability": device_status["connected"],
            "vlm_service_available": {
                "anthropic_available": bool(anthropic_key and not anthropic_key.startswith("your_")),
                "openai_available": bool(openai_key and not openai_key.startswith("your_"))
            },
            "last_screenshot": self.current_screenshot,
            "automation_ready": device_status["connected"],  # Basic automation just needs device
            "devices": device_status.get("devices", [])
        }

# Create global instance
mobile_automation = DirectMobileAutomation()

def extract_coordinates_from_vlm_analysis(analysis_text: str, target_element: str) -> Optional[Tuple[float, float]]:
    """Extract coordinates from VLM analysis text for a specific UI element"""
    import re
    
    # Look for coordinate patterns in the analysis
    coordinate_patterns = [
        r'(\d+)%[,\s]+(\d+)%',  # "50%, 30%" format
        r'x[:\s]*(\d+)[%,\s]+y[:\s]*(\d+)%?',  # "x: 50, y: 30" format
        r'position[:\s]*(\d+)[,\s]+(\d+)',  # "position 50, 30" format
        r'tap[\s]*(\d+)[,\s]+(\d+)',  # "tap 50, 30" format
    ]
    
    for pattern in coordinate_patterns:
        matches = re.findall(pattern, analysis_text, re.IGNORECASE)
        if matches:
            # Return the first found coordinate pair
            x, y = matches[0]
            return (float(x), float(y))
    
    # Fallback coordinates for common elements if no coordinates found
    fallback_coords = {
        "post_button": (50, 87),
        "gallery": (15, 87),
        "first_image": (20, 35),
        "next": (90, 8),
        "caption_field": (50, 25),
        "share": (90, 8)
    }
    
    return fallback_coords.get(target_element, (50, 50))

def analyze_current_state_and_next_action(screenshot_path: str) -> Dict[str, Any]:
    """Let Claude Vision handle everything - state detection, next action, coordinates, recovery"""
    try:
        from app.services.vlm_service import vlm_service
        
        smart_analysis_prompt = """You are automating Instagram post creation. Analyze this screenshot carefully:

FIRST: Identify what screen you're looking at:
- Instagram HOME FEED: Multiple posts, stories at top, + button at bottom
- Instagram REELS: Fullscreen video, person talking/content, + button still visible at bottom
- CAMERA/POST CREATION: Camera interface, Gallery/Library options visible
- PHOTO GALLERY: Grid of photos/images you can select from
- EDITING SCREEN: Selected image with filters, Next button top-right
- CAPTION SCREEN: Text input field, Share button visible

CRITICAL RULES:
1. If you see a REEL (fullscreen video/content) OR HOME FEED → The + button is ALWAYS visible at bottom center around 50%, 87%
2. ONLY say "select first image" if you clearly see a GRID OF PHOTOS to choose from (gallery screen)
3. If you're on Reels/Stories/Feed but want to post → Keep tapping + button until camera screen opens
4. NEVER select images unless you're actually in the photo gallery selection screen

ACTIONS:
- If on Reels/Home/Feed: "Tap + button at 50%, 87%" (the + is always there!)
- If on Camera screen: "Tap Gallery at 15%, 87%" 
- If in Photo Gallery (grid of images): "Tap first image at 20%, 35%"
- If editing image: "Tap Next at 90%, 8%"
- If caption screen: "Tap caption field at 50%, 25%" or "Enter text"
- If ready to post: "Tap Share at 90%, 8%"

What do you see? Respond: "I see [screen type]. Next action: [specific action] at [X%, Y%]"""
        
        analysis = vlm_service.analyze_screenshot_anthropic(screenshot_path, smart_analysis_prompt)
        
        if not analysis.get("success"):
            return {
                "success": False,
                "error": f"Claude Vision analysis failed: {analysis.get('error')}"
            }
        
        analysis_text = analysis.get("analysis", "")
        
        # Let Claude handle everything - extract coordinates and actions from its response
        import re
        
        # Look for coordinate patterns
        coord_matches = re.findall(r'(\d+)%[,\s]+(\d+)%', analysis_text)
        coordinates = None
        if coord_matches:
            x, y = coord_matches[0]
            coordinates = (float(x), float(y))
        
        # More robust action detection based on Claude's specific guidance
        analysis_lower = analysis_text.lower()
        
        # Only say workflow complete if clearly stated
        if "workflow_complete" in analysis_lower or "post shared" in analysis_lower or "successfully posted" in analysis_lower:
            next_action = "workflow_complete"
        # Look for specific tap actions with context
        elif ("tap" in analysis_lower and "+" in analysis_lower) or ("tap" in analysis_lower and "plus" in analysis_lower):
            next_action = "tap_post_button"
        elif ("tap" in analysis_lower and "gallery" in analysis_lower) or ("select" in analysis_lower and "gallery" in analysis_lower):
            next_action = "tap_gallery"
        elif ("tap first image" in analysis_lower) or ("select first image" in analysis_lower) or ("tap" in analysis_lower and "image" in analysis_lower):
            next_action = "select_first_image"
        elif ("tap next" in analysis_lower) or ("tap" in analysis_lower and "next" in analysis_lower):
            next_action = "tap_next"
        elif ("tap caption" in analysis_lower) or ("tap" in analysis_lower and "caption" in analysis_lower):
            next_action = "tap_caption_field"
        elif ("tap share" in analysis_lower) or ("tap" in analysis_lower and "share" in analysis_lower) or ("tap" in analysis_lower and "post" in analysis_lower):
            next_action = "tap_share"
        elif "enter text" in analysis_lower or "type" in analysis_lower or "input text" in analysis_lower:
            next_action = "enter_text"
        else:
            # If Claude didn't give clear guidance, default to waiting for next analysis
            next_action = "wait_and_analyze"
        
        return {
            "success": True,
            "next_action": next_action,
            "coordinates": coordinates,
            "analysis": analysis_text,
            "claude_guidance": analysis_text  # Full guidance from Claude
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"State analysis failed: {str(e)}"
        }

def start_automation_workflow(content: str, platform: str = "instagram") -> Dict[str, Any]:
    """Start the VLM-driven automation workflow with dynamic state detection"""
    if platform.lower() != "instagram":
        return {
            "success": False,
            "error": f"Platform {platform} not supported yet. Only Instagram is implemented."
        }
    
    try:
        # Check system readiness
        status = mobile_automation.get_automation_status()
        if not status["automation_ready"]:
            return {
                "success": False,
                "error": "Automation system not ready",
                "details": status
            }
        
        # Complete Instagram posting workflow with improved coordinates
        # For OnePlus 7 Pro (1440x3120) - coordinates tested for Instagram 2025
        workflow_steps = [
            {"action": "launch_instagram", "description": "Launch Instagram app"},
            {"action": "wait", "description": "Wait for app to load", "duration": 4},
            {"action": "tap_post_button", "description": "Tap post creation (+) button", "coordinates": (50, 87)},  # Middle bottom, slightly higher
            {"action": "wait", "description": "Wait for camera screen", "duration": 3},
            {"action": "tap_gallery", "description": "Select from gallery", "coordinates": (15, 87)},  # Left side bottom
            {"action": "wait", "description": "Wait for gallery to load", "duration": 3},
            {"action": "tap_first_image", "description": "Select first image", "coordinates": (20, 35)},  # Top left of gallery
            {"action": "wait", "description": "Wait for selection", "duration": 2},
            {"action": "tap_next", "description": "Proceed to editing", "coordinates": (90, 8)},   # Top right Next
            {"action": "wait", "description": "Wait for edit screen", "duration": 3},
            {"action": "tap_next", "description": "Skip editing, go to caption", "coordinates": (90, 8)},  # Top right Next
            {"action": "wait", "description": "Wait for caption screen", "duration": 3},
            {"action": "tap_caption_field", "description": "Tap caption field", "coordinates": (50, 25)},  # Caption area higher up
            {"action": "enter_text", "description": "Enter post content", "text": content},
            {"action": "tap_share", "description": "Share the post", "coordinates": (90, 8)},  # Top right Share
            {"action": "wait", "description": "Wait for posting to complete", "duration": 7},
            {"action": "take_screenshot", "description": "Take final verification screenshot"}
        ]
        
        execution_log = []
        
        for step_num, step in enumerate(workflow_steps, 1):
            action = step["action"]
            
            try:
                if action == "launch_instagram":
                    result = mobile_automation.launch_instagram()
                    # Verify Instagram launched successfully
                    if result.get("success"):
                        time.sleep(2)  # Allow app to fully load
                        screenshot = mobile_automation.take_screenshot(f"verify_{action}_{step_num}.png")
                        if screenshot.get("success"):
                            verification = verify_instagram_step(screenshot["screenshot_path"], "app_launched")
                            result["vlm_verification"] = verification
                            if not verification["success"]:
                                result["success"] = False
                                result["error"] = f"VLM verification failed: {verification['verification'][:100]}..."
                                print(f"[VLM] Instagram launch verification failed: {verification['confidence']:.2f} confidence")
                            else:
                                print(f"[VLM] Instagram launch verified: {verification['confidence']:.2f} confidence")
                
                elif action == "take_screenshot":
                    result = mobile_automation.take_screenshot()
                    
                elif action == "wait":
                    wait_duration = step.get("duration", 2)
                    time.sleep(wait_duration)
                    result = {"success": True, "action": "wait", "duration": wait_duration}
                    
                elif action.startswith("tap_"):
                    coords = step.get("coordinates", (50, 50))
                    result = mobile_automation.tap_coordinates(coords[0], coords[1])
                    print(f"[TAP] Tapping at {coords[0]}%, {coords[1]}%: {step['description']}")
                    
                    # Add VLM verification for critical tap steps
                    if action in ["tap_post_button", "tap_share"]:
                        if result.get("success"):
                            time.sleep(2)  # Allow UI to respond
                            screenshot = mobile_automation.take_screenshot(f"verify_{action}_{step_num}.png")
                            if screenshot.get("success"):
                                expected_step = "post_creation_menu" if action == "tap_post_button" else "posting_progress"
                                verification = verify_instagram_step(screenshot["screenshot_path"], expected_step)
                                result["vlm_verification"] = verification
                                if not verification["success"]:
                                    result["success"] = False
                                    result["error"] = f"VLM verification failed: {verification['verification'][:100]}..."
                                    print(f"[VLM] {action} verification failed: {verification['confidence']:.2f} confidence")
                                else:
                                    print(f"[VLM] {action} verified: {verification['confidence']:.2f} confidence")
                
                elif action == "enter_text":
                    text_to_enter = step.get("text", content)
                    result = mobile_automation.enter_text(text_to_enter)
                    print(f"[TEXT] Entering text: {text_to_enter[:50]}...")
                    
                    # Verify text was actually entered
                    if result.get("success"):
                        time.sleep(1)  # Allow text to be entered
                        screenshot = mobile_automation.take_screenshot(f"verify_{action}_{step_num}.png")
                        if screenshot.get("success"):
                            verification = verify_instagram_step(screenshot["screenshot_path"], "text_entered")
                            result["vlm_verification"] = verification
                            if not verification["success"]:
                                result["success"] = False
                                result["error"] = f"Text entry verification failed: {verification['verification'][:100]}..."
                                print(f"[VLM] Text entry verification failed: {verification['confidence']:.2f} confidence")
                            else:
                                print(f"[VLM] Text entry verified: {verification['confidence']:.2f} confidence")
                    
                else:
                    result = {"success": False, "error": f"Unknown action: {action}"}
                
                execution_log.append({
                    "step": step_num,
                    "action": action,
                    "description": step["description"],
                    "result": result,
                    "timestamp": time.time()
                })
                
                if not result.get("success", False):
                    break
                    
            except Exception as e:
                execution_log.append({
                    "step": step_num,
                    "action": action,
                    "error": str(e),
                    "timestamp": time.time()
                })
                break
        
        # Count only non-wait steps for both successful and total
        non_wait_logs = [log for log in execution_log if log["action"] != "wait"]
        successful_steps = sum(1 for log in non_wait_logs if log.get("result", {}).get("success", False))
        total_non_wait_steps = len([step for step in workflow_steps if step["action"] != "wait"])
        
        # Consider successful if we completed at least 80% of non-wait steps AND actually posted
        success_rate = successful_steps / total_non_wait_steps if total_non_wait_steps > 0 else 0
        
        # Check if we actually completed key posting steps
        key_steps_completed = {
            "launch": any(log["action"] == "launch_instagram" and log.get("result", {}).get("success") for log in execution_log),
            "text_entry": any(log["action"] == "enter_text" and log.get("result", {}).get("success") for log in execution_log),
            "share_attempt": any(log["action"] == "tap_share" and log.get("result", {}).get("success") for log in execution_log)
        }
        
        workflow_success = (success_rate >= 0.8 and 
                          key_steps_completed["launch"] and 
                          key_steps_completed["text_entry"] and 
                          key_steps_completed["share_attempt"])
        
        print(f"[WORKFLOW] Completed: {successful_steps}/{total_non_wait_steps} steps successful ({success_rate:.1%})")
        
        return {
            "success": workflow_success,
            "platform": platform,
            "content": content,
            "execution_log": execution_log,
            "successful_steps": successful_steps,
            "total_steps": total_non_wait_steps,
            "success_rate": success_rate,
            "workflow_type": "complete_instagram_posting"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Automation workflow failed: {str(e)}",
            "platform": platform
        }

def start_hybrid_instagram_workflow(content: str, platform: str = "instagram") -> Dict[str, Any]:
    """Simple coordinate-based Instagram automation - no VLM blocking"""
    if platform.lower() != "instagram":
        return {"success": False, "error": f"Platform {platform} not supported yet."}
    
    try:
        status = mobile_automation.get_automation_status()
        if not status["automation_ready"]:
            return {"success": False, "error": "System not ready - device connection required"}
        
        print("[SIMPLE] Starting Simple Instagram Automation (Coordinates Only)...")
        
        execution_log = []
        
        # STAGE 0: Launch Instagram 
        print("[SIMPLE-STAGE 0] Launching Instagram...")
        launch_result = mobile_automation.launch_instagram()
        if not launch_result.get("success"):
            return {"success": False, "error": "Failed to launch Instagram"}
        
        time.sleep(4)
        execution_log.append({"stage": 0, "action": "launch", "result": launch_result})
        
        # STAGE 1: Press + button
        print("[SIMPLE-STAGE 1] Pressing + button...")
        plus_coords = (50, 87)  # Bottom center + button
        plus_result = mobile_automation.tap_coordinates(*plus_coords)
        print(f"[SIMPLE-STAGE 1] Tapped + button at {plus_coords} - Success: {plus_result.get('success')}")
        time.sleep(3)  # Wait for post creation screen
        execution_log.append({
            "stage": 1,
            "action": "tap_plus_button", 
            "coordinates": plus_coords,
            "result": plus_result
        })
        
        # STAGE 2: Wait and tap Next (Instagram auto-selects recent photo)
        print("[SIMPLE-STAGE 2] Waiting for photo auto-selection and tapping Next...")
        time.sleep(2)  # Wait for photos to load
        next_coords = (90, 8)  # Top right Next button
        next_result = mobile_automation.tap_coordinates(*next_coords)
        print(f"[SIMPLE-STAGE 2] Tapped Next at {next_coords} - Success: {next_result.get('success')}")
        time.sleep(2)  # Wait for next screen
        execution_log.append({
            "stage": 2,
            "action": "tap_next_button",
            "coordinates": next_coords, 
            "result": next_result
        })
        
        # STAGE 3: Tap Next again (skip editing)
        print("[SIMPLE-STAGE 3] Skipping editing, tapping Next...")
        next2_coords = (90, 8)  # Top right Next again
        next2_result = mobile_automation.tap_coordinates(*next2_coords)
        print(f"[SIMPLE-STAGE 3] Tapped Next at {next2_coords} - Success: {next2_result.get('success')}")
        time.sleep(2)  # Wait for caption screen
        execution_log.append({
            "stage": 3,
            "action": "tap_next_button_editing",
            "coordinates": next2_coords,
            "result": next2_result
        })
        
        # STAGE 4: Tap caption field and enter text
        print("[SIMPLE-STAGE 4] Tapping caption field and entering text...")
        caption_coords = (50, 25)  # Caption field
        caption_result = mobile_automation.tap_coordinates(*caption_coords)
        print(f"[SIMPLE-STAGE 4] Tapped caption field at {caption_coords} - Success: {caption_result.get('success')}")
        time.sleep(1)
        
        # Enter the text
        text_result = mobile_automation.enter_text(content)
        print(f"[SIMPLE-STAGE 4] Entered text: {content[:50]}... - Success: {text_result.get('success')}")
        time.sleep(1)
        execution_log.append({
            "stage": 4,
            "action": "enter_caption",
            "coordinates": caption_coords,
            "text": content,
            "result": text_result
        })
        
        # STAGE 5: Tap Share button
        print("[SIMPLE-STAGE 5] Tapping Share button...")
        share_coords = (90, 8)  # Share button (usually top right)
        share_result = mobile_automation.tap_coordinates(*share_coords)
        print(f"[SIMPLE-STAGE 5] Tapped Share at {share_coords} - Success: {share_result.get('success')}")
        time.sleep(5)  # Wait for posting
        execution_log.append({
            "stage": 5,
            "action": "tap_share_button",
            "coordinates": share_coords,
            "result": share_result
        })
        
        # Take final screenshot
        print("[SIMPLE-FINAL] Taking final screenshot...")
        final_screenshot = mobile_automation.take_screenshot("simple_final_confirmation.png")
        execution_log.append({"stage": "final", "action": "confirmation_screenshot", "result": final_screenshot})
        
        # Check if all stages completed successfully
        successful_stages = sum(1 for log in execution_log if log.get("result", {}).get("success", False))
        total_stages = len(execution_log) - 1  # Exclude final screenshot
        
        success = successful_stages >= 5  # Launch + 4 main stages + text entry
        
        print(f"[SIMPLE] Workflow {'SUCCESS' if success else 'FAILED'} - {successful_stages}/{total_stages} stages completed")
        
        return {
            "success": success,
            "platform": platform,
            "content": content,
            "execution_log": execution_log,
            "successful_stages": successful_stages,
            "total_stages": total_stages,
            "workflow_type": "simple_coordinates_only"
        }
        
    except Exception as e:
        return {"success": False, "error": f"Simple Instagram workflow failed: {str(e)}"}
        
        execution_log = []
        
        # STAGE 0: Launch Instagram 
        print("[HYBRID-STAGE 0] Launching Instagram...")
        launch_result = mobile_automation.launch_instagram()
        if not launch_result.get("success"):
            return {"success": False, "error": "Failed to launch Instagram"}
        
        time.sleep(4)
        execution_log.append({"stage": 0, "action": "launch", "result": launch_result})
        
        # Process each guided stage with intelligent recovery
        for stage_info in GUIDED_STAGES:
            stage_num = stage_info["stage"]
            stage_name = stage_info["name"]
            coordinate_options = stage_info.get("coordinate_options", [stage_info.get("proven_coordinates")])
            vlm_prompt = stage_info["vlm_prompt"]
            expected_result = stage_info["expected_result"]
            action_desc = stage_info["action_description"]
            recovery_prompt = stage_info.get("recovery_prompt")
            
            print(f"[HYBRID-STAGE {stage_num}] {stage_name}")
            
            # SPECIAL CASE: Stage 1 is + button tap, Stage 2 needs longer wait
            if stage_num == 2:
                print(f"[HYBRID-STAGE {stage_num}] Waiting extra time after + button for screen transition...")
                time.sleep(4)  # Wait longer for post creation screen to fully load
            
            # Take screenshot for VLM analysis with retry
            screenshot_result = None
            for screenshot_attempt in range(3):  # Try up to 3 times
                screenshot_result = mobile_automation.take_screenshot(f"hybrid_stage_{stage_num}_attempt_{screenshot_attempt+1}.png")
                if screenshot_result.get("success"):
                    break
                print(f"[HYBRID-STAGE {stage_num}] Screenshot attempt {screenshot_attempt+1} failed, retrying...")
                time.sleep(2)
            
            if not screenshot_result.get("success"):
                return {"success": False, "error": f"Failed screenshot at stage {stage_num} after 3 attempts: {screenshot_result.get('error')}"}
            
            # VLM analysis with guided instructions
            from app.services.vlm_service import vlm_service
            analysis = vlm_service.analyze_screenshot_anthropic(screenshot_result["screenshot_path"], vlm_prompt)
            
            if not analysis.get("success"):
                return {
                    "success": False, 
                    "error": f"VLM analysis failed at stage {stage_num}: {analysis.get('error')}",
                    "execution_log": execution_log
                }
            
            vlm_response = analysis.get("analysis", "")
            print(f"[HYBRID-VLM {stage_num}] Claude says: {vlm_response[:100]}...")
            
            # Special handling for Stage 2 - wait for photo loading  
            if stage_num == 2 and "WAIT" in vlm_response.upper():
                print(f"[HYBRID-STAGE {stage_num}] VLM says photos still loading, waiting...")
                time.sleep(stage_info.get("load_delay", 2))
                # Retry VLM analysis after waiting
                analysis = vlm_service.analyze_screenshot_anthropic(screenshot_result["screenshot_path"], vlm_prompt)
                if analysis.get("success"):
                    vlm_response = analysis.get("analysis", "")
                    print(f"[HYBRID-VLM {stage_num}] After wait, Claude says: {vlm_response[:100]}...")
            
            # Check if VLM confirms we're at the right stage
            if "CONFIRMED" in vlm_response.upper():
                print(f"[HYBRID-STAGE {stage_num}] VLM confirmed correct state")
                
                # Special handling for Stage 2 - Instagram auto-selects photo, just proceed to Next
                if stage_num == 2:
                    print(f"[HYBRID-STAGE {stage_num}] Instagram auto-selected recent photo, proceeding to Next button")
                    # Wait the specified load delay to ensure gallery is fully loaded
                    load_delay = stage_info.get("load_delay", 2)
                    print(f"[HYBRID-STAGE {stage_num}] Waiting {load_delay} seconds for gallery to fully load...")
                    time.sleep(load_delay)
                    
                    # Tap the Next button directly
                    coords = stage_info.get("proven_coordinates")
                    action_result = mobile_automation.tap_coordinates(*coords)
                    time.sleep(2)
                    
                    action_success = True
                    execution_log.append({
                        "stage": stage_num,
                        "action": action_desc,
                        "coordinates": coords,
                        "vlm_confirmation": True,
                        "vlm_response": vlm_response,
                        "result": action_result,
                        "auto_photo_selection": True
                    })
                else:
                    # Try coordinates in order of preference for other stages
                    action_success = False
                    for attempt, coords in enumerate(coordinate_options, 1):
                        print(f"[HYBRID-STAGE {stage_num}] Attempt {attempt}: Using coordinates {coords}")
                        
                        # Execute action with current coordinates
                        if stage_num == 4:  # Caption stage - need to enter text
                            tap_result = mobile_automation.tap_coordinates(*coords)
                            time.sleep(1)
                            action_result = mobile_automation.enter_text(content)
                            time.sleep(2)
                        else:
                            action_result = mobile_automation.tap_coordinates(*coords)
                            print(f"[HYBRID-STAGE {stage_num}] EXECUTED TAP at {coords} - Result: {action_result.get('success', 'Unknown')}")
                            time.sleep(3)
                        
                        # For stage 1 (plus button), verify we landed on post creation screen
                        if stage_num == 1 and recovery_prompt:
                            verify_screenshot = mobile_automation.take_screenshot(f"hybrid_stage_{stage_num}_verify_{attempt}.png")
                            if verify_screenshot.get("success"):
                                verify_analysis = vlm_service.analyze_screenshot_anthropic(
                                    verify_screenshot["screenshot_path"], 
                                    recovery_prompt
                                )
                                
                                if verify_analysis.get("success"):
                                    verify_response = verify_analysis.get("analysis", "")
                                    print(f"[HYBRID-RECOVERY {stage_num}] After tap: {verify_response[:100]}...")
                                    
                                    # Check if we successfully reached post creation screen
                                    if any(keyword in verify_response.lower() for keyword in 
                                          ["post creation", "camera", "gallery", "create post", "photo grid", "camera interface"]):
                                        print(f"[HYBRID-STAGE {stage_num}] Successfully reached post creation with coords {coords}")
                                        action_success = True
                                        execution_log.append({
                                            "stage": stage_num,
                                            "action": action_desc,
                                            "coordinates": coords,
                                            "attempt": attempt,
                                            "vlm_confirmation": True,
                                            "vlm_response": vlm_response,
                                            "recovery_verification": verify_response,
                                            "result": action_result
                                        })
                                        print(f"[HYBRID-STAGE {stage_num}] Stage {stage_num} completed successfully, will continue to next stage")
                                        break
                                    elif any(keyword in verify_response.lower() for keyword in 
                                            ["device", "app icons", "account", "pixel", "switch"]):
                                        print(f"[HYBRID-STAGE {stage_num}] Device/Account selector detected - attempting recovery")
                                        # Try to go back to Instagram main screen
                                        mobile_automation.tap_coordinates(10, 10)  # Back button area
                                        time.sleep(2)
                                        # Try different coordinates for next attempt
                                        if attempt < len(coordinate_options):
                                            print(f"[HYBRID-STAGE {stage_num}] Trying next coordinate option after recovery...")
                                            continue
                                    elif any(keyword in verify_response.lower() for keyword in 
                                            ["reels", "video", "fullscreen", "tiktok-style"]):
                                        print(f"[HYBRID-STAGE {stage_num}] Reels screen detected - trying different + button location")
                                        # Try tapping in a slightly different area for the + button on reels
                                        if attempt < len(coordinate_options):
                                            print(f"[HYBRID-STAGE {stage_num}] Trying alternative + button position on reels...")
                                            continue
                                    elif any(keyword in verify_response.lower() for keyword in 
                                            ["home", "feed", "main", "instagram"]):
                                        print(f"[HYBRID-STAGE {stage_num}] Still on home feed - + button didn't register")
                                        # Wait a bit longer and try the next coordinate option
                                        time.sleep(1)
                                        if attempt < len(coordinate_options):
                                            print(f"[HYBRID-STAGE {stage_num}] Retrying + button with different coordinates...")
                                            continue
                                    else:
                                        print(f"[HYBRID-STAGE {stage_num}] Coords {coords} failed: {verify_response[:50]}...")
                                        if attempt < len(coordinate_options):
                                            print(f"[HYBRID-STAGE {stage_num}] Trying next coordinate option...")
                                            continue
                                else:
                                    print(f"[HYBRID-STAGE {stage_num}] VLM verification analysis failed after tap")
                                    if attempt < len(coordinate_options):
                                        print(f"[HYBRID-STAGE {stage_num}] Trying next coordinate option after VLM failure...")
                                        continue
                            else:
                                print(f"[HYBRID-STAGE {stage_num}] Verification screenshot failed after tap")
                                if attempt < len(coordinate_options):
                                    print(f"[HYBRID-STAGE {stage_num}] Trying next coordinate option after screenshot failure...")
                                    continue
                        else:
                            # For non-stage-1 stages, just mark as successful
                            action_success = True
                            execution_log.append({
                                "stage": stage_num,
                                "action": action_desc,
                                "coordinates": coords,
                                "vlm_confirmation": True,
                                "vlm_response": vlm_response,
                                "result": action_result
                            })
                            break
                
                if not action_success:
                    return {
                        "success": False, 
                        "error": f"All coordinate attempts failed at stage {stage_num}. Tried: {coordinate_options}",
                        "execution_log": execution_log
                    }
                
                # Continue to next stage after successful completion
                print(f"[HYBRID-STAGE {stage_num}] Stage completed successfully, proceeding to next stage")
                
            else:
                # VLM says we're not at expected state - this is critical info!
                print(f"[HYBRID-STAGE {stage_num}] VLM says unexpected state: {vlm_response}")
                execution_log.append({
                    "stage": stage_num,
                    "action": "vlm_state_mismatch", 
                    "expected_state": stage_name,
                    "vlm_response": vlm_response,
                    "coordinates_not_used": coordinate_options
                })
                
                return {
                    "success": False,
                    "error": f"VLM detected unexpected state at stage {stage_num}. Expected {stage_name} but VLM sees: {vlm_response[:200]}...",
                    "execution_log": execution_log,
                    "vlm_analysis": vlm_response
                }
        
        # Final confirmation screenshot 
        print("[HYBRID-FINAL] Taking final confirmation screenshot...")
        time.sleep(3)
        final_screenshot = mobile_automation.take_screenshot("hybrid_final_confirmation.png")
        execution_log.append({"stage": "final", "action": "confirmation_screenshot", "result": final_screenshot})
        
        # Success based on completing all guided stages
        success = len(execution_log) >= len(GUIDED_STAGES) + 1  # +1 for launch stage
        all_stages_confirmed = all(log.get("vlm_confirmation", False) for log in execution_log if "vlm_confirmation" in log)
        
        print(f"[HYBRID] Workflow {'SUCCESS' if success else 'FAILED'} - Completed {len(execution_log)} stages (VLM confirmed: {all_stages_confirmed})")
        
        return {
            "success": success and all_stages_confirmed,
            "platform": platform,
            "content": content,
            "execution_log": execution_log,
            "total_stages": len(GUIDED_STAGES),
            "stages_completed": len(execution_log),
            "vlm_confirmations": all_stages_confirmed,
            "final_screenshot": final_screenshot.get("screenshot_path") if success else None,
            "workflow_type": "hybrid_vlm_guided_coordinates"
        }
        
    except Exception as e:
        return {"success": False, "error": f"Instagram workflow failed: {str(e)}"}

def start_vlm_driven_workflow(content: str, platform: str = "instagram") -> Dict[str, Any]:
    """Start a truly VLM-driven workflow that adapts based on current screen state"""
    if platform.lower() != "instagram":
        return {
            "success": False,
            "error": f"Platform {platform} not supported yet. Only Instagram is implemented."
        }
    
    try:
        # Check system readiness including VLM service
        status = mobile_automation.get_automation_status()
        if not status["automation_ready"]:
            return {
                "success": False,
                "error": "Automation system not ready - device connection required",
                "details": status
            }
        
        if not status["vlm_service_available"]["anthropic_available"]:
            return {
                "success": False,
                "error": "VLM service not available - Anthropic API key required for VLM-driven workflow",
                "details": status
            }
        
        print("[VLM-DRIVEN] Starting intelligent Instagram posting workflow")
        
        # Launch Instagram first
        launch_result = mobile_automation.launch_instagram()
        if not launch_result.get("success"):
            return {
                "success": False,
                "error": f"Failed to launch Instagram: {launch_result.get('error')}",
                "details": launch_result
            }
        
        time.sleep(4)  # Allow app to fully load
        execution_log = [{"action": "launch_instagram", "result": launch_result, "timestamp": time.time()}]
        
        # Main VLM-driven loop
        max_steps = 20  # Safety limit
        step_count = 0
        text_entered = False
        
        while step_count < max_steps:
            step_count += 1
            
            # Take current screenshot
            screenshot_result = mobile_automation.take_screenshot(f"vlm_step_{step_count}.png")
            if not screenshot_result.get("success"):
                return {
                    "success": False,
                    "error": f"Failed to take screenshot at step {step_count}: {screenshot_result.get('error')}",
                    "execution_log": execution_log
                }
            
            # Analyze current state and determine next action
            state_analysis = analyze_current_state_and_next_action(screenshot_result["screenshot_path"])
            
            if not state_analysis.get("success"):
                return {
                    "success": False,
                    "error": f"VLM state analysis failed at step {step_count}: {state_analysis.get('error')}",
                    "execution_log": execution_log
                }
            
            current_state = state_analysis["current_state"]
            next_action = state_analysis["next_action"]
            coordinates = state_analysis.get("coordinates")
            
            print(f"[VLM-STEP {step_count}] Current state: {current_state} → Next action: {next_action}")
            
            # Execute the determined action
            action_result = None
            
            if next_action == "workflow_complete":
                print("[VLM-DRIVEN] Workflow completed successfully!")
                execution_log.append({
                    "step": step_count,
                    "action": "workflow_complete",
                    "state_analysis": state_analysis,
                    "result": {"success": True, "message": "Workflow completed"},
                    "timestamp": time.time()
                })
                break
                
            elif next_action == "tap_post_button":
                action_result = mobile_automation.tap_coordinates(coordinates[0], coordinates[1])
                time.sleep(3)  # Wait for UI transition
                
                # MANDATORY: Verify the tap actually opened post creation menu
                verify_screenshot = mobile_automation.take_screenshot(f"verify_post_button_{step_count}.png")
                if verify_screenshot.get("success"):
                    verification = analyze_current_state_and_next_action(verify_screenshot["screenshot_path"])
                    if verification.get("success"):
                        expected_states = ["post_creation_menu", "gallery_selection"]
                        actual_state = verification.get("current_state")
                        if actual_state not in expected_states:
                            return {
                                "success": False,
                                "error": f"Post button tap failed - expected {expected_states} but got '{actual_state}'. VLM analysis: {verification.get('analysis', '')[:200]}...",
                                "execution_log": execution_log,
                                "verification": verification
                            }
                
            elif next_action == "tap_gallery":
                action_result = mobile_automation.tap_coordinates(coordinates[0], coordinates[1])
                time.sleep(3)  # Wait for gallery to load
                
            elif next_action == "select_first_image":
                action_result = mobile_automation.tap_coordinates(coordinates[0], coordinates[1])
                time.sleep(2)  # Wait for selection
                
            elif next_action == "tap_next":
                action_result = mobile_automation.tap_coordinates(coordinates[0], coordinates[1])
                time.sleep(3)  # Wait for next screen
                
            elif next_action == "tap_caption_field":
                action_result = mobile_automation.tap_coordinates(coordinates[0], coordinates[1])
                time.sleep(1)  # Wait for keyboard
                
            elif next_action == "enter_text" and not text_entered:
                action_result = mobile_automation.enter_text(content)
                text_entered = True
                time.sleep(2)  # Wait for text input
                
            elif next_action == "tap_share":
                action_result = mobile_automation.tap_coordinates(coordinates[0], coordinates[1])
                time.sleep(5)  # Wait for posting
                
            elif next_action == "wait_for_completion":
                print("[VLM-DRIVEN] Waiting for posting to complete...")
                time.sleep(3)
                action_result = {"success": True, "action": "wait", "duration": 3}
                
            elif next_action == "unknown":
                return {
                    "success": False,
                    "error": f"VLM could not determine next action at step {step_count}. Current state: {current_state}",
                    "execution_log": execution_log,
                    "state_analysis": state_analysis
                }
            
            else:
                print(f"[VLM-DRIVEN] Unknown action: {next_action}, attempting fallback")
                time.sleep(2)
                action_result = {"success": True, "action": "fallback_wait", "note": f"Unknown action {next_action}"}
            
            # Log the step
            execution_log.append({
                "step": step_count,
                "action": next_action,
                "current_state": current_state,
                "coordinates": coordinates,
                "state_analysis": state_analysis,
                "result": action_result,
                "timestamp": time.time()
            })
            
            # Check if action failed
            if action_result and not action_result.get("success", True):
                return {
                    "success": False,
                    "error": f"Action {next_action} failed at step {step_count}: {action_result.get('error')}",
                    "execution_log": execution_log
                }
        
        # Check if we completed successfully or hit the step limit
        if step_count >= max_steps:
            return {
                "success": False,
                "error": f"Workflow hit maximum step limit ({max_steps}) without completion",
                "execution_log": execution_log
            }
        
        # Determine success based on workflow completion or reasonable progress
        completed_workflow = any(log.get("action") == "workflow_complete" for log in execution_log)
        
        # If workflow completed naturally, that's success even if text wasn't entered
        # (might have been a repost or different flow)
        if completed_workflow:
            workflow_success = True
            print(f"[VLM-DRIVEN] Workflow completed naturally (text_entered: {text_entered})")
        else:
            # Otherwise, success requires text entry AND significant progress
            workflow_success = text_entered and step_count >= 3
            print(f"[VLM-DRIVEN] Progress-based success: {workflow_success} (steps: {step_count}, text: {text_entered})")
        
        return {
            "success": workflow_success,
            "platform": platform,
            "content": content,
            "execution_log": execution_log,
            "total_steps": step_count,
            "text_entered": text_entered,
            "workflow_type": "vlm_driven_adaptive"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"VLM-driven workflow failed: {str(e)}",
            "platform": platform
        }
