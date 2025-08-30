import subprocess
import time
import os
import sys
from datetime import datetime

# Add backend to path for imports
backend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'backend')
sys.path.append(backend_path)

try:
    from app.services.vlm_service_updated import is_instagram_post_creation_screen
except ImportError:
    # Fallback function if VLM service not available
    def is_instagram_post_creation_screen(image_path):
        return {"is_post_creation": False, "reason": "VLM service not available"}

# CHANGE: Updated with tested coordinates for Instagram + button
# Tested and working coordinates for screen 1440x3120
PLUS_BUTTON_COORDINATES = [(50.0, 92.0), (50.0, 90.0), (50.0, 94.0), (50.0, 91.0), (50.0, 93.0)]

SCREENSHOT_DIR = "temp_screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

def take_screenshot(filename="screenshot.png"):
    """
    Capture a screenshot from the device using adb exec-out for speed.
    CHANGE: Optimized screenshot capture method.
    """
    try:
        filepath = os.path.join(SCREENSHOT_DIR, filename)
        cmd = ["adb", "exec-out", "screencap", "-p"]
        with open(filepath, "wb") as f:
            subprocess.run(cmd, stdout=f, check=True)
        return {"success": True, "screenshot_path": filepath}
    except subprocess.CalledProcessError as e:
        return {"success": False, "error": str(e)}

def tap_coordinates(x, y, is_percentage=True):
    """
    Tap on screen using adb input.
    If is_percentage=True, convert to absolute coords using screen size.
    """
    try:
        if is_percentage:
            screen_size = subprocess.run(["adb", "shell", "wm", "size"], capture_output=True, text=True)
            width, height = map(int, screen_size.stdout.strip().split()[-1].split("x"))
            abs_x = int((x / 100) * width)
            abs_y = int((y / 100) * height)
        else:
            abs_x, abs_y = x, y

        subprocess.run(["adb", "shell", f"input tap {abs_x} {abs_y}"], check=True)
        time.sleep(1)
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}

def launch_instagram():
    """
    Launch Instagram app.
    """
    try:
        subprocess.run(["adb", "shell", "monkey", "-p", "com.instagram.android", "-c", "android.intent.category.LAUNCHER", "1"], check=True)
        time.sleep(3)
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}

def start_hybrid_instagram_workflow(content, platform="instagram"):
    """
    Updated Instagram posting workflow with retry logic and VLM validation.
    CHANGE: Added retries, VLM check, fail-safe exit.
    """
    try:
        launch_result = launch_instagram()
        if not launch_result["success"]:
            return {"success": False, "error": "Failed to launch Instagram"}

        for idx, coords in enumerate(PLUS_BUTTON_COORDINATES):
            print(f"[INFO] Attempt {idx+1}: Tapping '+' at {coords}")
            tap_coordinates(coords[0], coords[1], is_percentage=True)

            # Take screenshot after tap
            screenshot_name = f"plus_attempt_{idx+1}.png"
            screenshot = take_screenshot(screenshot_name)
            if not screenshot["success"]:
                return {"success": False, "error": "Screenshot failed after tapping '+' button"}

            # Analyze screenshot with VLM
            analysis = is_instagram_post_creation_screen(screenshot["screenshot_path"])
            if analysis.get("is_post_creation"):
                print("[INFO] Successfully reached post creation screen")
                return {"success": True, "stage": "post_creation", "details": analysis}

            print(f"[WARN] Not post creation screen: {analysis.get('reason', 'Unknown')}")

        return {"success": False, "error": "Failed to open post creation screen after all retries"}
    except Exception as e:
        return {"success": False, "error": str(e)}
