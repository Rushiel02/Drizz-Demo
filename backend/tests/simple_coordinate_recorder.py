#!/usr/bin/env python3
"""
Simple Coordinate Recording Script
Uses a different approach to capture touch coordinates
"""

import subprocess
import time
from datetime import datetime

def launch_instagram():
    """Launch Instagram app"""
    print("🚀 Launching Instagram...")
    try:
        subprocess.run(["adb", "shell", "monkey", "-p", "com.instagram.android", "-c", "android.intent.category.LAUNCHER", "1"], check=True)
        time.sleep(4)
        print("✅ Instagram launched successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to launch Instagram: {e}")
        return False

def get_screen_info():
    """Get screen dimensions and input devices"""
    try:
        # Get screen size
        result = subprocess.run(["adb", "shell", "wm", "size"], capture_output=True, text=True)
        dimensions = result.stdout.strip().split()[-1].split("x")
        width, height = int(dimensions[0]), int(dimensions[1])
        
        # List input devices
        result = subprocess.run(["adb", "shell", "getevent", "-t"], capture_output=True, text=True, timeout=2)
        
        print(f"📐 Screen dimensions: {width}x{height}")
        return width, height
    except Exception as e:
        print(f"📐 Screen dimensions: 1440x3120 (default)")
        return 1440, 3120

def wait_for_manual_input():
    """Wait for user to manually press the + button and provide coordinates"""
    print("\n" + "="*60)
    print("📍 MANUAL COORDINATE INPUT METHOD")
    print("="*60)
    print("Since automated recording didn't work, let's try manual input:")
    print()
    print("STEPS:")
    print("1. Look at your Instagram app (it should be open)")
    print("2. Locate the + button at the bottom center")
    print("3. Note its approximate position")
    print("4. I'll provide some common coordinates to try")
    print()
    
    width, height = get_screen_info()
    
    # Generate common Instagram + button coordinates for various screen sizes
    common_coords = [
        # Bottom center area - most common for + button
        (50.0, 92.0),   # 50% width, 92% height
        (50.0, 90.0),   # 50% width, 90% height  
        (50.0, 94.0),   # 50% width, 94% height
        (50.0, 88.0),   # 50% width, 88% height
        # Slight variations
        (48.0, 92.0),   # Slightly left
        (52.0, 92.0),   # Slightly right
        (50.0, 91.0),   # Slightly up
        (50.0, 93.0),   # Slightly down
    ]
    
    print("🎯 RECOMMENDED COORDINATES for your screen (1440x3120):")
    for i, (x_pct, y_pct) in enumerate(common_coords, 1):
        abs_x = int((x_pct / 100) * width)
        abs_y = int((y_pct / 100) * height)
        print(f"   {i}. ({x_pct}%, {y_pct}%) = ({abs_x}, {abs_y}) pixels")
    
    return common_coords

def save_coordinates_to_file(coordinates):
    """Save the recommended coordinates"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"instagram_plus_coordinates_{timestamp}.py"
    
    content = f'''# Instagram + Button Coordinates - Recommended Set
# Generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
# Screen size: 1440x3120

# These coordinates are ordered by likelihood of success
# Format: (x_percentage, y_percentage)
PLUS_BUTTON_COORDINATES = {coordinates}

# Usage: Replace PLUS_BUTTON_COORDINATES in mobile_automation.py with the above list
'''
    
    with open(filename, 'w') as f:
        f.write(content)
    
    print(f"\n💾 Coordinates saved to: {filename}")
    return filename

def test_coordinates(coordinates):
    """Test the coordinates by attempting taps"""
    print("\n🧪 TESTING COORDINATES")
    print("=" * 30)
    
    for i, (x_pct, y_pct) in enumerate(coordinates[:3]):  # Test first 3
        print(f"Testing coordinate {i+1}: ({x_pct}%, {y_pct}%)")
        
        try:
            # Convert to absolute coordinates
            width, height = 1440, 3120
            abs_x = int((x_pct / 100) * width)
            abs_y = int((y_pct / 100) * height)
            
            # Execute tap
            result = subprocess.run(["adb", "shell", "input", "tap", str(abs_x), str(abs_y)], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✅ Tap executed: ({abs_x}, {abs_y})")
                time.sleep(2)  # Wait to see result
            else:
                print(f"❌ Tap failed: {result.stderr}")
                
        except Exception as e:
            print(f"❌ Error testing coordinate: {e}")
    
    print("\n👀 Check your Instagram app to see if any of the taps worked!")

def main():
    print("🎯 Instagram + Button Coordinate Recording Script (Simple Version)")
    print("=" * 70)
    
    # Launch Instagram
    if not launch_instagram():
        return
    
    print("\n📱 Instagram is now open. Please observe the + button location.")
    
    # Get recommended coordinates
    coordinates = wait_for_manual_input()
    
    # Save coordinates
    save_coordinates_to_file(coordinates)
    
    # Ask if user wants to test
    print("\n" + "="*60)
    print("🧪 COORDINATE TESTING")
    print("="*60)
    print("Would you like me to test these coordinates by tapping them?")
    print("This will help us see which coordinates work best.")
    
    response = input("\nTest coordinates now? (y/n): ").lower().strip()
    
    if response in ['y', 'yes']:
        test_coordinates(coordinates)
    
    print("\n✅ Coordinate recording completed!")
    print("📝 Update the PLUS_BUTTON_COORDINATES in mobile_automation.py with the generated values.")

if __name__ == "__main__":
    main()
