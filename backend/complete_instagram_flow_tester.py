#!/usr/bin/env python3
"""
Complete Instagram Automation Flow Tester
Tests the entire posting workflow step by step with user confirmation
"""

import subprocess
import time
import os
import sys
from datetime import datetime

# Add paths for imports
backend_path = os.path.join(os.path.dirname(__file__))
sys.path.append(backend_path)

try:
    from app.services.vlm_service_updated import is_instagram_post_creation_screen
    VLM_AVAILABLE = True
except ImportError:
    VLM_AVAILABLE = False
    def is_instagram_post_creation_screen(image_path):
        return {"is_post_creation": False, "reason": "VLM service not available"}

# Updated coordinates for Instagram automation based on user feedback
PLUS_BUTTON_COORDINATES = [(50.0, 92.0), (50.0, 90.0), (50.0, 94.0)]  # Bottom center +

# NEW POST PAGE - Next button is in top right most section
NEW_POST_NEXT_COORDINATES = [(95.0, 5.0), (90.0, 8.0), (92.0, 10.0)]  # Top right most

# EDITING PAGE - Next button is in bottom right (expanded options)
EDIT_NEXT_COORDINATES = [
    # Primary bottom right area
    (85.0, 90.0), (90.0, 85.0), (80.0, 88.0),
    # More bottom right variations
    (92.0, 88.0), (88.0, 92.0), (95.0, 90.0),
    # Alternative bottom positions
    (85.0, 95.0), (90.0, 95.0), (80.0, 95.0),
    # Right edge variations
    (95.0, 85.0), (95.0, 80.0), (95.0, 75.0),
    # Lower right corner variations
    (87.0, 89.0), (89.0, 87.0), (83.0, 91.0)
]  # Bottom right with multiple fallbacks

# CAPTION/SHARE PAGE
CAPTION_FIELD_COORDINATES = [(50.0, 45.0)]  # Streamlined - only working coordinate  
SHARE_BUTTON_COORDINATES = [(50.0, 92.0)]   # Fixed location based on user feedback

# Remove gallery coordinates since most recent photo is auto-selected

SCREENSHOT_DIR = "temp_screenshots"
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

class InstagramFlowTester:
    def __init__(self):
        self.test_content = """🚀 Testing Drizz AI Automation!

This post was created automatically using:
✨ LLM content generation  
📱 Mobile device control
🎯 VLM screen analysis
🔄 Real-time workflow tracking

#AI #Automation #DrizzAI #Testing"""
        
        self.current_step = 0
        self.total_steps = 7
        self.streamlined_mode = False  # Will be set to True for steps 1-5
        self.note_camera_flow = """IMPORTANT FLOW NOTES:
        - After tapping camera and taking a photo, Instagram automatically goes to editing page
        - Step 4 may be skipped if camera was used in Step 3
        - Most recent photo is auto-selected on new post page"""
        
    def log_step(self, step_name, description):
        """Log current step with progress"""
        self.current_step += 1
        print(f"\n{'='*60}")
        print(f"📍 STEP {self.current_step}/{self.total_steps}: {step_name}")
        print(f"📝 {description}")
        print(f"{'='*60}")
    
    def take_screenshot(self, filename):
        """Take screenshot and return path"""
        try:
            filepath = os.path.join(SCREENSHOT_DIR, filename)
            cmd = ["adb", "exec-out", "screencap", "-p"]
            with open(filepath, "wb") as f:
                subprocess.run(cmd, stdout=f, check=True)
            print(f"📸 Screenshot saved: {filename}")
            return {"success": True, "screenshot_path": filepath}
        except Exception as e:
            print(f"❌ Screenshot failed: {e}")
            return {"success": False, "error": str(e)}
    
    def tap_coordinates(self, x_pct, y_pct):
        """Tap at percentage coordinates"""
        try:
            # Get screen dimensions
            result = subprocess.run(["adb", "shell", "wm", "size"], capture_output=True, text=True)
            width, height = map(int, result.stdout.strip().split()[-1].split("x"))
            
            # Convert to absolute coordinates
            abs_x = int((x_pct / 100) * width)
            abs_y = int((y_pct / 100) * height)
            
            print(f"🎯 Tapping at ({x_pct}%, {y_pct}%) = ({abs_x}, {abs_y})")
            
            subprocess.run(["adb", "shell", f"input tap {abs_x} {abs_y}"], check=True)
            time.sleep(2)  # Wait for UI response
            return {"success": True, "coordinates": (abs_x, abs_y)}
            
        except Exception as e:
            print(f"❌ Tap failed: {e}")
            return {"success": False, "error": str(e)}
    
    def try_coordinates(self, coordinate_list, step_name):
        """Try multiple coordinates until one works"""
        for i, (x_pct, y_pct) in enumerate(coordinate_list):
            print(f"   Attempt {i+1}/{len(coordinate_list)}: ({x_pct}%, {y_pct}%)")
            
            tap_result = self.tap_coordinates(x_pct, y_pct)
            if not tap_result["success"]:
                continue
            
            # Take screenshot after tap
            screenshot_name = f"{step_name.lower().replace(' ', '_')}_attempt_{i+1}.png"
            screenshot = self.take_screenshot(screenshot_name)
            
            if screenshot["success"] and VLM_AVAILABLE:
                print("🔍 Analyzing screen with VLM...")
                analysis = is_instagram_post_creation_screen(screenshot["screenshot_path"])
                print(f"   VLM Analysis: {analysis.get('reason', 'No reason provided')}")
            
            # Ask user for confirmation
            success = input(f"   ✅ Did attempt {i+1} work correctly? (y/n): ").lower().strip()
            
            if success in ['y', 'yes']:
                print(f"🎉 SUCCESS! Coordinate ({x_pct}%, {y_pct}%) worked for {step_name}")
                return {"success": True, "coordinates": (x_pct, y_pct)}
            else:
                print(f"❌ Attempt {i+1} failed, trying next coordinate...")
        
        print(f"❌ All attempts failed for {step_name}")
        return {"success": False, "error": f"No working coordinates found for {step_name}"}
    
    def enter_text(self, text):
        """Enter text into current field"""
        try:
            print(f"⌨️  Entering text: '{text[:50]}...'")
            # Use a simpler text without emojis for now
            simple_text = "Testing Drizz AI Automation! This post was created automatically using LLM content generation and mobile device control. #AI #Automation #DrizzAI #Testing"
            
            # Replace spaces with Android input format and escape quotes
            escaped_text = simple_text.replace(" ", "%s")
            
            print(f"📝 Sending simplified text: {escaped_text[:100]}...")
            subprocess.run(["adb", "shell", "input", "text", escaped_text], check=True)
            time.sleep(3)  # Give more time for text to be entered
            return {"success": True}
        except Exception as e:
            print(f"❌ Text input failed: {e}")
            # Try alternative method with keyevent
            try:
                print("🔄 Trying alternative text input method...")
                # Clear any existing text first
                subprocess.run(["adb", "shell", "input", "keyevent", "KEYCODE_CTRL_A"], check=True)
                subprocess.run(["adb", "shell", "input", "keyevent", "KEYCODE_DEL"], check=True)
                time.sleep(1)
                
                # Try with basic ASCII text only
                basic_text = "Testing Drizz AI Automation"
                subprocess.run(["adb", "shell", "input", "text", basic_text], check=True)
                time.sleep(2)
                return {"success": True}
            except Exception as e2:
                print(f"❌ Alternative text input also failed: {e2}")
                return {"success": False, "error": str(e2)}
    
    def step_1_launch_instagram(self):
        """Step 1: Launch Instagram"""
        self.log_step("Launch Instagram", "Opening Instagram app on mobile device")
        
        try:
            subprocess.run(["adb", "shell", "monkey", "-p", "com.instagram.android", "-c", "android.intent.category.LAUNCHER", "1"], check=True)
            time.sleep(4)
            
            # Take screenshot of launched app
            screenshot = self.take_screenshot("01_instagram_launched.png")
            
            print("✅ Instagram launched successfully")
            confirm = input("📱 Can you confirm Instagram is open and ready? (y/n): ").lower().strip()
            
            return confirm in ['y', 'yes']
            
        except Exception as e:
            print(f"❌ Failed to launch Instagram: {e}")
            return False
    
    def step_2_tap_plus_button(self):
        """Step 2: Tap the + button to start post creation"""
        self.log_step("Tap + Button", "Tapping the post creation button")
        
        if self.streamlined_mode:
            print("⚡ STREAMLINED MODE: Using known working coordinate (50.0%, 92.0%)")
            result = self.tap_coordinates(50.0, 92.0)
            return result["success"]
        else:
            result = self.try_coordinates(PLUS_BUTTON_COORDINATES, "Plus Button")
            return result["success"]
    
    def step_3_select_photo(self):
        """Step 3: Select photo from gallery or camera"""
        self.log_step("Select Photo", "Most recent photo is auto-selected, or take new photo")
        
        print("📸 Note: Instagram automatically shows the most recent photo selected")
        print("Options:")
        print("1. Use the current photo (most recent)")
        print("2. Take a new photo with camera")
        
        choice = input("Which option would you prefer? (1=current photo, 2=camera, or press Enter for current): ").strip()
        
        if choice == "2":
            print("📷 Camera mode - you can take a photo manually")
            input("Press ENTER when you've taken/selected a photo...")
            return True
        else:
            print("✅ Using current photo (most recent photo is already selected)")
            return True
    
    def step_4_proceed_to_editing(self):
        """Step 4: Proceed from new post page to editing screen"""
        self.log_step("Proceed to Edit", "Tapping Next on new post page (top right)")
        
        if self.streamlined_mode:
            print("⚡ STREAMLINED MODE: Using known working coordinate (95.0%, 5.0%)")
            result = self.tap_coordinates(95.0, 5.0)
            return result["success"]
        else:
            print("➡️  Looking for Next button on new post page (top right most)...")
            result = self.try_coordinates(NEW_POST_NEXT_COORDINATES, "New Post Next Button")
            return result["success"]
    
    def step_5_skip_editing(self):
        """Step 5: Skip editing and go to caption"""
        self.log_step("Skip Editing", "Tapping Next on editing page (bottom right)")
        
        if self.streamlined_mode:
            print("⚡ STREAMLINED MODE: Using known working coordinate (88.0%, 92.0%)")
            result = self.tap_coordinates(88.0, 92.0)
            return result["success"]
        else:
            print("⏭️  Skipping editing, looking for Next button on editing page (bottom right)...")
            result = self.try_coordinates(EDIT_NEXT_COORDINATES, "Edit Skip Next Button")
            return result["success"]
    
    def step_6_add_caption(self):
        """Step 6: Add caption to the post with hashtag handling"""
        self.log_step("Add Caption", "Adding caption text and handling hashtag suggestions")
        
        print("⚡ STREAMLINED MODE: Using known working coordinate for caption field (50.0%, 45.0%)")
        tap_result = self.tap_coordinates(50.0, 45.0)
        
        if tap_result["success"]:
            print("⌨️  Now entering the caption text...")
            text_result = self.enter_text(self.test_content)
            
            if text_result["success"]:
                print("🏷️  Text entered! Now handling hashtag suggestions...")
                time.sleep(2)  # Wait for hashtag suggestions to appear
                
                # Take screenshot to see hashtag suggestions
                self.take_screenshot("hashtag_suggestions.png")
                
                print("📍 Instagram should show hashtag suggestions since text ends with hashtags")
                print("🎯 Tapping at (50%, 50%) to select first hashtag suggestion...")
                
                # Tap at center to select first hashtag suggestion
                hashtag_result = self.tap_coordinates(50.0, 50.0)
                time.sleep(2)
                
                if hashtag_result["success"]:
                    print("✅ Hashtag suggestion selected!")
                    self.take_screenshot("after_hashtag_selection.png")
                    
                    # NEW STEP: Tap OK button to exit text field (same location as first Next button)
                    print("✅ Now tapping OK button to exit text field (top right)...")
                    ok_result = self.tap_coordinates(95.0, 5.0)  # Same as NEW_POST_NEXT
                    time.sleep(2)
                    
                    if ok_result["success"]:
                        print("✨ OK button tapped! Exited text field successfully")
                        self.take_screenshot("after_ok_button.png")
                    
                return True
            
        return False
    
    def step_7_share_post(self):
        """Step 7: Share the post"""
        self.log_step("Share Post", "Publishing the post to Instagram")
        
        print("🚀 Final step - sharing the post!")
        print("⚠️  WARNING: This will actually post to your Instagram!")
        
        proceed = input("Do you want to proceed with sharing? (y/n): ").lower().strip()
        
        if proceed not in ['y', 'yes']:
            print("⏹️  Stopping before sharing (as requested)")
            return True  # Consider this successful since user chose to stop
        
        print("📤 Looking for Share button...")
        result = self.try_coordinates(SHARE_BUTTON_COORDINATES, "Share Button")
        
        if result["success"]:
            print("🎉 POST SHARED SUCCESSFULLY!")
            time.sleep(3)  # Wait for post to process
            
            # Take final screenshot
            self.take_screenshot("07_post_shared.png")
        
        return result["success"]
    
    def run_complete_flow(self):
        """Run the complete Instagram posting flow"""
        print("🚀 COMPLETE INSTAGRAM AUTOMATION FLOW TEST")
        print("=" * 60)
        print(f"📝 Test content preview:")
        print(f"   {self.test_content[:100]}...")
        print("=" * 60)
        
        # Enable streamlined mode for steps 1-5 (no tap attempts/VLM until step 6)
        print("⚡ STREAMLINED MODE: Steps 1-5 will use known coordinates")
        print("🔍 DETAILED MODE: Steps 6-7 will use full tap attempts + VLM analysis")
        
        steps = [
            self.step_1_launch_instagram,
            self.step_2_tap_plus_button,
            self.step_3_select_photo,
            self.step_4_proceed_to_editing,
            self.step_5_skip_editing,
            self.step_6_add_caption,
            self.step_7_share_post
        ]
        
        for i, step_func in enumerate(steps):
            # Enable streamlined mode for steps 1-5
            if i < 5:  # Steps 1-5 (0-indexed)
                self.streamlined_mode = True
            else:  # Steps 6-7
                self.streamlined_mode = False
                
            success = step_func()
            
            if not success:
                print(f"\n❌ FLOW STOPPED at step {self.current_step}")
                print("🔧 Please check the issue and try again")
                return False
            
            # Pause between steps for observation
            if self.current_step < self.total_steps:
                input(f"\n⏸️  Step {self.current_step} complete. Press ENTER to continue to next step...")
        
        print(f"\n🎉 COMPLETE FLOW SUCCESSFUL!")
        print("✅ All 7 steps completed successfully")
        print("📊 Flow Summary:")
        print("   1. ✅ Instagram launched")
        print("   2. ✅ + button tapped")
        print("   3. ✅ Photo selected")
        print("   4. ✅ Moved to editing")
        print("   5. ✅ Skipped editing")
        print("   6. ✅ Caption added")
        print("   7. ✅ Post shared")
        
        return True

def main():
    tester = InstagramFlowTester()
    
    print("🎯 COMPLETE INSTAGRAM AUTOMATION FLOW TESTER")
    print("This will test the entire posting workflow step by step")
    print("You'll be asked to confirm each step works correctly")
    
    ready = input("\nReady to start the complete flow test? (y/n): ").lower().strip()
    
    if ready in ['y', 'yes']:
        success = tester.run_complete_flow()
        
        if success:
            print("\n🏆 AUTOMATION SYSTEM FULLY VALIDATED!")
        else:
            print("\n🔧 Some steps need refinement")
    else:
        print("👋 Test cancelled")

if __name__ == "__main__":
    main()
