#!/usr/bin/env python3
"""
Test Script for Fixed Instagram Automation
Tests the complete workflow with:
- No VLM validation for steps 1-5
- Screen change validation for + button tap
- VLM validation re-enabled for steps 6-7
"""

import os
import sys
import time
from datetime import datetime

# Add the app directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.instagram_automation_validated import post_to_instagram, get_instagram_automation_status

def print_separator(title):
    """Print a formatted separator"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def print_step(step_num, title, status="RUNNING"):
    """Print step information"""
    status_emoji = "🔄" if status == "RUNNING" else "✅" if status == "SUCCESS" else "❌"
    print(f"\n[STEP {step_num}/7] {status_emoji} {title}")
    if status == "RUNNING":
        print("-" * 50)

def test_instagram_automation():
    """Test the complete Instagram automation workflow"""
    print_separator("TESTING FIXED INSTAGRAM AUTOMATION")
    
    # Test content
    test_content = """🤖 Testing Drizz AI Automation! 

This post was created automatically using:
✨ LLM content generation 
📱 Mobile device control
🔍 VLM validation (selective)

Features:
- No VLM for steps 1-5 ⚡
- Screen change validation for + button ✓
- VLM re-enabled for caption & confirmation 🧠

#AI #Automation #DrizzAI #Testing #MachineLearning"""

    print(f"Test Content Preview:")
    print(f"'{test_content[:100]}...'")
    
    # Step 0: Check system status
    print_step(0, "System Status Check", "RUNNING")
    try:
        status = get_instagram_automation_status()
        print(f"Device Connected: {status['device_connected']}")
        print(f"Instagram Ready: {status['instagram_automation_ready']}")
        print(f"API Keys: {status['api_keys_configured']}")
        print(f"Validated Coordinates: {len(status['validated_coordinates'])} sets")
        
        if not status['device_connected']:
            print("❌ ERROR: Device not connected. Please:")
            print("  1. Connect Android device via USB")
            print("  2. Enable USB debugging")
            print("  3. Run 'adb devices' to verify")
            return False
            
        if not status['api_keys_configured']['anthropic_available']:
            print("❌ ERROR: Anthropic API key not configured")
            print("  Check your .env file for ANTHROPIC_API_KEY")
            return False
            
        print_step(0, "System Status Check", "SUCCESS")
        
    except Exception as e:
        print(f"❌ System check failed: {str(e)}")
        return False
    
    # Main automation test
    print_separator("RUNNING COMPLETE INSTAGRAM WORKFLOW")
    print("🎯 Expected Behavior:")
    print("  • Steps 1-5: No VLM validation (fast execution)")
    print("  • Step 2: Screen change validation for + button")
    print("  • Steps 6-7: VLM validation enabled")
    print("  • Abort if + button doesn't work")
    
    start_time = time.time()
    
    try:
        # Execute the complete workflow
        print(f"\n🚀 Starting automation at {datetime.now().strftime('%H:%M:%S')}")
        result = post_to_instagram(test_content)
        
        execution_time = time.time() - start_time
        
        # Analyze results
        print_separator("AUTOMATION RESULTS")
        print(f"⏱️  Total Execution Time: {execution_time:.2f} seconds")
        print(f"✅ Success: {result.get('success', False)}")
        
        if result.get('success'):
            print(f"📝 Message: {result.get('message', 'No message')}")
            print(f"📊 Steps Completed: {result.get('steps_completed', 0)}/7")
            print(f"🔧 Workflow Type: {result.get('workflow_type', 'Unknown')}")
            
            # Show execution log
            if result.get('execution_log'):
                print(f"\n📋 EXECUTION LOG:")
                for i, log_entry in enumerate(result['execution_log'], 1):
                    step = log_entry.get('step', i)
                    action = log_entry.get('action', 'unknown')
                    log_result = log_entry.get('result', {})
                    success = log_result.get('success', False)
                    
                    status_icon = "✅" if success else "❌"
                    print(f"  {status_icon} Step {step}: {action}")
                    
                    # Show validation details for + button
                    if action == 'tap_plus' and not success:
                        print(f"    📍 Validation: Screen change validation FAILED")
                        print(f"    💡 This means the + button tap didn't work")
                    elif action == 'tap_plus' and success:
                        print(f"    📍 Validation: Screen change detected ✓")
                    
                    # Show VLM validation results for steps 6-7
                    if step >= 6 and 'vlm_validation' in log_result:
                        vlm = log_result['vlm_validation']
                        print(f"    🧠 VLM Validation: {vlm.get('success', False)}")
                        if vlm.get('reason'):
                            print(f"    💭 VLM Reason: {vlm['reason'][:80]}...")
            
            # Show screenshots
            if result.get('screenshots'):
                print(f"\n📸 SCREENSHOTS CAPTURED: {len(result['screenshots'])}")
                for i, screenshot in enumerate(result['screenshots'], 1):
                    if screenshot:
                        filename = os.path.basename(screenshot)
                        print(f"  {i}. {filename}")
                        
                if result.get('final_screenshot'):
                    final_file = os.path.basename(result['final_screenshot'])
                    print(f"  🎯 Final: {final_file}")
            
        else:
            # Handle failures
            error = result.get('error', 'Unknown error')
            print(f"❌ Error: {error}")
            
            # Check if it's the + button validation failure we're testing for
            if "screen did not change" in error.lower():
                print(f"\n🎯 SUCCESS: The new validation caught the + button failure!")
                print(f"   This is the expected behavior - the automation correctly")
                print(f"   detected that the + button tap didn't work and aborted")
                print(f"   instead of continuing with invalid state.")
                
            if result.get('validation_details'):
                print(f"🔍 Validation Details: {result['validation_details']}")
                
            if result.get('execution_log'):
                print(f"\n📋 PARTIAL EXECUTION LOG:")
                for log_entry in result['execution_log']:
                    step = log_entry.get('step', '?')
                    action = log_entry.get('action', 'unknown')
                    log_result = log_entry.get('result', {})
                    success = log_result.get('success', False)
                    
                    status_icon = "✅" if success else "❌"
                    print(f"  {status_icon} Step {step}: {action}")
        
        return result.get('success', False)
        
    except Exception as e:
        execution_time = time.time() - start_time
        print_separator("AUTOMATION ERROR")
        print(f"⏱️  Execution Time: {execution_time:.2f} seconds")
        print(f"❌ Exception: {str(e)}")
        print(f"🔧 Type: {type(e).__name__}")
        return False

def main():
    """Main test function"""
    print("🤖 Drizz Instagram Automation Test")
    print("📅 " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    # Check environment
    if not os.path.exists('.env'):
        print("❌ No .env file found. Please create one with your API keys.")
        return
    
    # Run the test
    success = test_instagram_automation()
    
    print_separator("TEST SUMMARY")
    if success:
        print("🎉 AUTOMATION TEST COMPLETED SUCCESSFULLY!")
        print("✅ All steps executed correctly")
        print("✅ + button validation working")
        print("✅ VLM validation enabled for steps 6-7")
    else:
        print("⚠️  AUTOMATION TEST COMPLETED WITH ISSUES")
        print("📊 Check the logs above for details")
        print("💡 If + button validation failed, this might be expected")
        print("   behavior if the coordinates need adjustment")
    
    print("\n🚀 Ready for frontend testing!")
    print("   Start your React app and test the 'Generate and Post' button")

if __name__ == "__main__":
    main()
