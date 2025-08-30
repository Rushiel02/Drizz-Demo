#!/usr/bin/env python3
"""
Test individual coordinates one by one
"""

import subprocess
import time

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

def test_coordinate(coord_num, x_pct, y_pct, wait_time=5):
    """Test a specific coordinate"""
    width, height = 1440, 3120
    abs_x = int((x_pct / 100) * width)
    abs_y = int((y_pct / 100) * height)
    
    print(f"\n🎯 TESTING COORDINATE #{coord_num}")
    print(f"   Percentage: ({x_pct}%, {y_pct}%)")
    print(f"   Pixels: ({abs_x}, {abs_y})")
    print(f"   ⏱️  Tapping in 3 seconds...")
    
    time.sleep(3)
    
    try:
        result = subprocess.run(["adb", "shell", "input", "tap", str(abs_x), str(abs_y)], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"   ✅ Tap executed!")
            print(f"   👀 Please check if this opened the post creation screen...")
            print(f"   ⏳ Waiting {wait_time} seconds for you to observe...")
            time.sleep(wait_time)
            return True
        else:
            print(f"   ❌ Tap failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def main():
    print("🎯 INDIVIDUAL COORDINATE TESTING")
    print("=" * 50)
    
    # Launch Instagram first
    if not launch_instagram():
        return
    
    coordinates = [
        (1, 50.0, 92.0),  # Coordinate 1
        (2, 50.0, 90.0),  # Coordinate 2  
        (3, 50.0, 94.0),  # Coordinate 3
    ]
    
    print("\n📋 We'll test each coordinate individually.")
    print("After each tap, please tell me if it successfully opened the post creation screen.")
    
    for coord_num, x_pct, y_pct in coordinates:
        
        # Wait for user confirmation before next test
        if coord_num > 1:
            input(f"\nPress ENTER when ready to test coordinate #{coord_num}...")
        
        test_coordinate(coord_num, x_pct, y_pct, wait_time=8)
        
        # Ask for feedback
        response = input(f"Did coordinate #{coord_num} successfully open the post creation screen? (y/n): ").lower().strip()
        
        if response in ['y', 'yes']:
            print(f"🎉 SUCCESS! Coordinate #{coord_num} works: ({x_pct}%, {y_pct}%)")
            
            # Ask if they want to continue testing others
            continue_test = input("Do you want to test the remaining coordinates too? (y/n): ").lower().strip()
            if continue_test not in ['y', 'yes']:
                print(f"✅ Perfect! We'll use coordinate #{coord_num}: ({x_pct}%, {y_pct}%)")
                break
        else:
            print(f"❌ Coordinate #{coord_num} didn't work. Moving to next...")
    
    print("\n" + "="*50)
    print("🏁 TESTING COMPLETE!")
    print("Let me know which coordinate(s) worked and I'll update the automation!")

if __name__ == "__main__":
    main()
