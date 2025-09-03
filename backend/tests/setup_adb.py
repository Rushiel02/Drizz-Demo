#!/usr/bin/env python3
"""
ADB Setup and Detection Script for Windows
This script helps detect, install, and configure ADB for the mobile automation project.
"""

import os
import sys
import subprocess
import requests
import zipfile
import shutil
from pathlib import Path


def check_adb_in_path():
    """Check if ADB is available in system PATH"""
    try:
        result = subprocess.run(['adb', 'version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=10)
        if result.returncode == 0:
            return True, result.stdout.strip()
    except FileNotFoundError:
        pass
    except subprocess.TimeoutExpired:
        pass
    return False, "ADB not found in PATH"


def find_adb_in_common_locations():
    """Find ADB in common installation locations"""
    common_paths = [
        # Android SDK locations
        os.path.expanduser("~/AppData/Local/Android/Sdk/platform-tools/adb.exe"),
        "C:\\Users\\%s\\AppData\\Local\\Android\\Sdk\\platform-tools\\adb.exe" % os.getenv('USERNAME'),
        "C:\\Android\\sdk\\platform-tools\\adb.exe",
        "C:\\android-sdk\\platform-tools\\adb.exe",
        
        # Standalone ADB installations
        "C:\\adb\\adb.exe",
        "C:\\platform-tools\\adb.exe",
        
        # Program Files
        "C:\\Program Files\\Android\\android-sdk\\platform-tools\\adb.exe",
        "C:\\Program Files (x86)\\Android\\android-sdk\\platform-tools\\adb.exe",
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            return True, path
    
    return False, "ADB not found in common locations"


def download_adb_tools():
    """Download ADB platform tools from Google"""
    print("Downloading ADB platform tools...")
    
    url = "https://dl.google.com/android/repository/platform-tools-latest-windows.zip"
    download_path = "platform-tools.zip"
    extract_path = "platform-tools"
    
    try:
        # Download
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(download_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        # Extract
        with zipfile.ZipFile(download_path, 'r') as zip_ref:
            zip_ref.extractall(".")
        
        # Clean up
        os.remove(download_path)
        
        adb_path = os.path.join(extract_path, "adb.exe")
        if os.path.exists(adb_path):
            return True, os.path.abspath(adb_path)
        else:
            return False, "ADB not found in extracted files"
            
    except Exception as e:
        return False, f"Download failed: {str(e)}"


def test_adb_connection(adb_path=None):
    """Test ADB connection with device"""
    cmd = [adb_path or 'adb', 'devices']
    
    try:
        result = subprocess.run(cmd, 
                              capture_output=True, 
                              text=True, 
                              timeout=15)
        
        if result.returncode == 0:
            devices = []
            lines = result.stdout.split('\n')[1:]  # Skip header
            for line in lines:
                if line.strip() and 'device' in line:
                    device_id = line.split('\t')[0]
                    devices.append(device_id)
            
            return True, {
                "connected": len(devices) > 0,
                "devices": devices,
                "output": result.stdout.strip()
            }
        else:
            return False, f"ADB command failed: {result.stderr}"
            
    except subprocess.TimeoutExpired:
        return False, "ADB command timed out"
    except Exception as e:
        return False, f"ADB test failed: {str(e)}"


def update_env_file(adb_path):
    """Update .env file with ADB path"""
    env_file = ".env"
    
    # Read existing env file
    env_vars = {}
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            for line in f:
                if '=' in line and not line.strip().startswith('#'):
                    key, value = line.strip().split('=', 1)
                    env_vars[key] = value
    
    # Update ADB path
    env_vars['ADB_PATH'] = adb_path
    
    # Write back to file
    with open(env_file, 'w') as f:
        f.write("# Drizz Demo Environment Configuration\n")
        f.write("# Updated by setup_adb.py\n\n")
        
        for key, value in env_vars.items():
            f.write(f"{key}={value}\n")
    
    print(f"Updated {env_file} with ADB_PATH={adb_path}")


def main():
    """Main setup function"""
    print("🔧 ADB Setup and Detection Script")
    print("=" * 40)
    
    # Step 1: Check if ADB is in PATH
    print("1. Checking if ADB is in system PATH...")
    path_available, path_result = check_adb_in_path()
    
    if path_available:
        print(f"✅ ADB found in PATH: {path_result}")
        adb_path = "adb"  # Use system PATH
    else:
        print(f"❌ {path_result}")
        
        # Step 2: Look in common locations
        print("\n2. Searching common ADB installation locations...")
        found_local, local_path = find_adb_in_common_locations()
        
        if found_local:
            print(f"✅ ADB found at: {local_path}")
            adb_path = local_path
        else:
            print(f"❌ {local_path}")
            
            # Step 3: Download ADB tools
            print("\n3. Downloading ADB platform tools...")
            download_success, download_result = download_adb_tools()
            
            if download_success:
                print(f"✅ ADB downloaded to: {download_result}")
                adb_path = download_result
            else:
                print(f"❌ {download_result}")
                print("\n❌ SETUP FAILED: Could not obtain ADB tools")
                print("\nManual installation steps:")
                print("1. Download Android Platform Tools from: https://developer.android.com/studio/releases/platform-tools")
                print("2. Extract the zip file")
                print("3. Add the platform-tools directory to your system PATH")
                print("4. Or update ADB_PATH in your .env file with the full path to adb.exe")
                return False
    
    # Step 4: Test ADB connection
    print(f"\n4. Testing ADB connection...")
    test_success, test_result = test_adb_connection(adb_path)
    
    if test_success:
        device_info = test_result
        print(f"✅ ADB connection test successful")
        print(f"   Connected devices: {len(device_info['devices'])}")
        
        if device_info['connected']:
            print(f"   Device IDs: {', '.join(device_info['devices'])}")
        else:
            print("   No devices connected (this is OK - connect your device when ready)")
        
        # Update env file
        print(f"\n5. Updating environment configuration...")
        update_env_file(adb_path)
        
        print("\n✅ ADB SETUP COMPLETE!")
        print("\nNext steps:")
        print("1. Connect your Android device via USB")
        print("2. Enable Developer Options and USB Debugging")
        print("3. Allow USB debugging when prompted on device")
        print("4. Test the connection using the VLM Tester in the web app")
        
        return True
        
    else:
        print(f"❌ ADB connection test failed: {test_result}")
        print("\nTroubleshooting:")
        print("1. Make sure ADB is properly installed")
        print("2. Check that your device is connected via USB")
        print("3. Enable Developer Options on your device")
        print("4. Enable USB Debugging in Developer Options")
        print("5. Allow USB debugging when prompted on your device")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
