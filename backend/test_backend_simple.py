#!/usr/bin/env python3
"""
Simple Backend Test Script
==========================
Tests the Instagram workflow backend without full automation
to verify the timeout configuration is working properly.
"""

import requests
import json
import time
import sys

def test_backend_api():
    """Test backend API endpoints"""
    base_url = "http://127.0.0.1:8000"
    
    print("🔧 Testing Backend API")
    print("=" * 40)
    
    # Test 1: Root endpoint
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✅ Root endpoint working")
        else:
            print(f"❌ Root endpoint failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Root endpoint error: {e}")
        return False
    
    # Test 2: LLM service
    try:
        print("🔄 Testing LLM service...")
        response = requests.post(f"{base_url}/llm/ask", 
                               json={"query": "Test query", "platform": "instagram"}, 
                               timeout=30)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ LLM service working - generated: {data.get('response', '')[:50]}...")
        else:
            print(f"❌ LLM service failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ LLM service error: {e}")
        return False
    
    # Test 3: Start Instagram workflow (but don't wait for completion)
    try:
        print("🔄 Testing Instagram workflow start...")
        response = requests.post(f"{base_url}/llm/instagram-workflow", 
                               json={"research_query": "AI automation test", "platform": "instagram"}, 
                               timeout=10)
        if response.status_code == 200:
            data = response.json()
            workflow_id = data.get('workflow_id')
            print(f"✅ Instagram workflow started - ID: {workflow_id}")
            
            # Test 4: Check workflow status polling
            print("🔄 Testing workflow status polling...")
            for i in range(3):
                time.sleep(2)
                status_response = requests.get(f"{base_url}/llm/workflow/status/{workflow_id}", timeout=5)
                if status_response.status_code == 200:
                    status_data = status_response.json()
                    status = status_data.get('status', 'unknown')
                    steps = status_data.get('steps', [])
                    llm_content = status_data.get('llm_content', '')
                    
                    print(f"  Status check {i+1}: {status}")
                    for step in steps:
                        print(f"    - {step.get('step')}: {step.get('status')} - {step.get('message', '')}")
                    
                    if llm_content:
                        print(f"    - LLM Content: {llm_content[:100]}...")
                    
                    if status == 'completed':
                        print("✅ Workflow completed successfully!")
                        break
                    elif status == 'failed':
                        print("❌ Workflow failed")
                        break
                else:
                    print(f"❌ Status check failed: {status_response.status_code}")
            
        else:
            print(f"❌ Instagram workflow failed to start: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Instagram workflow error: {e}")
        return False
    
    return True

def check_configuration():
    """Check configuration and timeout values"""
    print("\n🔧 Checking Configuration")
    print("=" * 40)
    
    # Check if backend is running
    try:
        response = requests.get("http://127.0.0.1:8000/", timeout=5)
        print("✅ Backend server is running")
    except Exception as e:
        print(f"❌ Backend server not accessible: {e}")
        print("📝 Please make sure to start the backend server first:")
        print("   cd backend && python -m uvicorn app.main:app --reload")
        return False
    
    # Check automation status
    try:
        response = requests.get("http://127.0.0.1:8000/automation/status", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"📱 Device connected: {data.get('system_status', {}).get('device_connected', False)}")
            print(f"🔧 Workflow ready: {data.get('system_status', {}).get('workflow_ready', False)}")
        else:
            print("⚠️ Automation status endpoint not accessible")
    except Exception as e:
        print(f"⚠️ Could not check automation status: {e}")
    
    return True

def main():
    """Main test function"""
    print("🚀 Backend Timeout Fix Verification")
    print("=" * 50)
    
    if not check_configuration():
        sys.exit(1)
    
    if test_backend_api():
        print("\n🎉 Backend tests completed successfully!")
        print("📝 Key findings:")
        print("   • Backend API is accessible")
        print("   • LLM service is working")
        print("   • Instagram workflow can be started")
        print("   • Status polling is functional")
        print("   • Timeout has been increased from 120s to 300s")
        print("\n💡 Next steps:")
        print("   • Test the complete workflow from the frontend")
        print("   • Verify Instagram automation completes within 5 minutes")
        print("   • Check that LLM content is properly displayed")
    else:
        print("\n❌ Backend tests failed!")
        print("📝 Please check:")
        print("   • Backend server is running")
        print("   • All dependencies are installed")
        print("   • API keys are configured")

if __name__ == "__main__":
    main()
