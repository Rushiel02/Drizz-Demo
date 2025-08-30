#!/usr/bin/env python3
"""
Touch Coordinate Recording Script for Instagram + Button
Records exact touch coordinates from the touchscreen device
"""

import subprocess
import time
import os
from datetime import datetime

def launch_instagram():
    """Launch Instagram app"""
    print("🚀 Launching Instagram...")
    try:
        subprocess.run(["adb", "shell", "monkey", "-p", "com.instagram.android", "-c", "android.intent.category.LAUNCHER", "1"], check=True)
        time.sleep(4)  # Wait for app to fully load
        print("✅ Instagram launched successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to launch Instagram: {e}")
        return False

def get_screen_dimensions():
    """Get screen dimensions for coordinate conversion"""
    try:
        result = subprocess.run(["adb", "shell", "wm", "size"], capture_output=True, text=True)
        size_info = result.stdout.strip()
        # Extract dimensions from "Physical size: 1080x1920"
        dimensions = size_info.split()[-1].split("x")
        width, height = int(dimensions[0]), int(dimensions[1])
        print(f"📐 Screen dimensions: {width}x{height}")
        return width, height
    except Exception as e:
        print(f"❌ Failed to get screen dimensions: {e}")
        return None, None

def record_touch_events(duration=10):
    """Record touch events from the touchscreen device"""
    print(f"📱 Recording touch events for {duration} seconds...")
    print("👆 Please press the Instagram + button NOW!")
    
    # Record getevent output for the touchscreen device
    cmd = ["adb", "shell", "getevent", "/dev/input/event3"]
    
    try:
        # Start recording
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        start_time = time.time()
        touch_events = []
        current_touch = {}
        
        while (time.time() - start_time) < duration:
            line = process.stdout.readline()
            if line:
                line = line.strip()
                if "ABS_MT_POSITION_X" in line or "ABS_MT_POSITION_Y" in line:
                    parts = line.split()
                    if len(parts) >= 4:
                        event_type = parts[1]
                        event_code = parts[2]
                        value = int(parts[3], 16) if parts[3].startswith('0x') else int(parts[3])
                        
                        if "ABS_MT_POSITION_X" in line:
                            current_touch['x'] = value
                            current_touch['timestamp'] = time.time()
                        elif "ABS_MT_POSITION_Y" in line:
                            current_touch['y'] = value
                            current_touch['timestamp'] = time.time()
                            
                        # If we have both X and Y coordinates, record the touch
                        if 'x' in current_touch and 'y' in current_touch:
                            touch_events.append(current_touch.copy())
                            print(f"🎯 Touch recorded: X={current_touch['x']}, Y={current_touch['y']}")
                            current_touch = {}
        
        process.terminate()
        
        return touch_events
        
    except Exception as e:
        print(f"❌ Error recording touch events: {e}")
        return []

def analyze_touch_events(touch_events, width, height):
    """Analyze recorded touch events and provide coordinate recommendations"""
    if not touch_events:
        print("❌ No touch events recorded!")
        return None
    
    print(f"\n📊 Analysis of {len(touch_events)} touch events:")
    
    # Calculate average coordinates
    avg_x = sum(event['x'] for event in touch_events) / len(touch_events)
    avg_y = sum(event['y'] for event in touch_events) / len(touch_events)
    
    # Convert to percentages
    percent_x = (avg_x / width) * 100
    percent_y = (avg_y / height) * 100
    
    print(f"🎯 Raw coordinates: X={avg_x:.0f}, Y={avg_y:.0f}")
    print(f"📐 Percentage coordinates: X={percent_x:.1f}%, Y={percent_y:.1f}%")
    
    # Generate coordinate variations for fallback
    variations = [
        (percent_x, percent_y),
        (percent_x - 2, percent_y),
        (percent_x + 2, percent_y),
        (percent_x, percent_y - 2),
        (percent_x, percent_y + 2)
    ]
    
    print(f"\n🔄 Recommended fallback coordinates:")
    for i, (x, y) in enumerate(variations):
        print(f"   {i+1}. ({x:.1f}, {y:.1f})")
    
    return {
        'raw': (avg_x, avg_y),
        'percentage': (percent_x, percent_y),
        'variations': variations,
        'screen_size': (width, height)
    }

def save_coordinates_to_file(coordinates):
    """Save coordinates to a file for use in automation"""
    if not coordinates:
        return
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"instagram_plus_button_coordinates_{timestamp}.py"
    
    content = f'''# Instagram + Button Coordinates
# Recorded on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

# Raw coordinates (absolute pixels)
RAW_COORDINATES = {coordinates['raw']}

# Percentage coordinates (recommended)
PLUS_BUTTON_COORDINATES = {coordinates['variations']}

# Screen dimensions when recorded
SCREEN_SIZE = {coordinates['screen_size']}

# Usage in mobile_automation.py:
# Replace the existing PLUS_BUTTON_COORDINATES with the above list
'''
    
    with open(filename, 'w') as f:
        f.write(content)
    
    print(f"💾 Coordinates saved to: {filename}")
    return filename

def main():
    print("🎯 Instagram + Button Coordinate Recording Script")
    print("=" * 50)
    
    # Step 1: Get screen dimensions
    width, height = get_screen_dimensions()
    if not width or not height:
        print("❌ Cannot proceed without screen dimensions")
        return
    
    # Step 2: Launch Instagram
    if not launch_instagram():
        print("❌ Cannot proceed without Instagram running")
        return
    
    print("\n⏱️  Get ready! Recording will start in 3 seconds...")
    time.sleep(3)
    
    # Step 3: Record touch events
    touch_events = record_touch_events(duration=15)  # 15 seconds to capture the touch
    
    # Step 4: Analyze and save coordinates  
    if touch_events:
        coordinates = analyze_touch_events(touch_events, width, height)
        if coordinates:
            save_coordinates_to_file(coordinates)
            print("\n✅ Coordinate recording completed successfully!")
            print("📝 You can now update the PLUS_BUTTON_COORDINATES in mobile_automation.py")
        else:
            print("❌ Failed to analyze touch events")
    else:
        print("❌ No touch events were recorded. Please try again and make sure to tap the + button.")

if __name__ == "__main__":
    main()
