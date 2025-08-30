#!/usr/bin/env python3
"""
Full Workflow Test Script
=========================
Monitors the complete Instagram workflow to identify where timeouts occur
"""

import requests
import json
import time
import sys

def monitor_full_workflow():
    """Monitor a complete Instagram workflow to see where timeout occurs"""
    base_url = "http://127.0.0.1:8000"
    
    print("🚀 Starting Full Instagram Workflow Test")
    print("=" * 60)
    print("⏱️ This will monitor the complete workflow (up to 5 minutes)")
    print("📱 Make sure the mobile device is connected and Instagram is accessible")
    print()
    
    # Start the workflow
    try:
        print("🔄 Starting Instagram workflow...")
        start_time = time.time()
        response = requests.post(f"{base_url}/llm/instagram-workflow", 
                               json={"research_query": "AI automation in mobile apps", "platform": "instagram"}, 
                               timeout=10)
        
        if response.status_code != 200:
            print(f"❌ Failed to start workflow: {response.status_code}")
            print(response.text)
            return False
            
        data = response.json()
        workflow_id = data.get('workflow_id')
        print(f"✅ Workflow started successfully - ID: {workflow_id}")
        print()
        
        # Monitor workflow progress
        last_status = None
        check_count = 0
        max_checks = 90  # 90 checks * 2 seconds = 3 minutes maximum
        
        while check_count < max_checks:
            check_count += 1
            elapsed = time.time() - start_time
            
            try:
                status_response = requests.get(f"{base_url}/llm/workflow/status/{workflow_id}", timeout=5)
                if status_response.status_code != 200:
                    print(f"❌ Status check failed: {status_response.status_code}")
                    break
                    
                status_data = status_response.json()
                current_status = status_data.get('status', 'unknown')
                steps = status_data.get('steps', [])
                llm_content = status_data.get('llm_content', '')
                workflow_result = status_data.get('workflow_result')
                error = status_data.get('error')
                
                # Only print updates when status changes
                if current_status != last_status or check_count % 5 == 0:  # Print every 10 seconds
                    print(f"⏱️ [{elapsed:.1f}s] Status: {current_status}")
                    
                    for i, step in enumerate(steps, 1):
                        step_name = step.get('step', 'unknown')
                        step_status = step.get('status', 'unknown')
                        step_message = step.get('message', '')
                        
                        status_icon = "✅" if step_status == "completed" else "🔄" if step_status == "in_progress" else "⏳" if step_status == "pending" else "❌"
                        print(f"  {status_icon} Step {i}: {step_name} - {step_status}")
                        if step_message:
                            print(f"      └─ {step_message}")
                    
                    if llm_content and last_status != current_status:
                        print(f"📝 LLM Content: {llm_content[:150]}...")
                    
                    if error:
                        print(f"❌ Error: {error}")
                    
                    print()
                
                last_status = current_status
                
                # Check for completion or failure
                if current_status == 'completed':
                    print(f"🎉 Workflow completed successfully after {elapsed:.1f} seconds!")
                    if workflow_result:
                        result_status = workflow_result.get('success', False)
                        print(f"📊 Automation result: {'✅ Success' if result_status else '❌ Failed'}")
                        if not result_status:
                            print(f"   Error: {workflow_result.get('error', 'Unknown error')}")
                        else:
                            print(f"   Steps completed: {workflow_result.get('steps_completed', 'unknown')}")
                            print(f"   Screenshots: {len(workflow_result.get('screenshots', []))}")
                    return True
                    
                elif current_status == 'failed':
                    print(f"❌ Workflow failed after {elapsed:.1f} seconds")
                    if error:
                        print(f"   Error: {error}")
                    if workflow_result:
                        print(f"   Automation error: {workflow_result.get('error', 'Unknown error')}")
                        if 'timeout' in workflow_result.get('error', '').lower():
                            print(f"🔍 TIMEOUT DETECTED!")
                            print(f"   This confirms the original timeout issue at {elapsed:.1f}s")
                    return False
                
                time.sleep(2)  # Check every 2 seconds
                
            except Exception as e:
                print(f"❌ Status check error: {e}")
                break
        
        # If we get here, we hit the max checks
        final_elapsed = time.time() - start_time
        print(f"⏰ Test completed after {final_elapsed:.1f} seconds ({max_checks} checks)")
        print(f"📊 Final status: {last_status}")
        print("🔍 The workflow may still be running in the background")
        
        return False
        
    except Exception as e:
        print(f"❌ Workflow test error: {e}")
        return False

def main():
    """Main test function"""
    print("🔧 Full Workflow Monitoring")
    print("📋 This test will:")
    print("   • Start a complete Instagram workflow")
    print("   • Monitor progress every 2 seconds")
    print("   • Detect exactly when/where timeouts occur")
    print("   • Show LLM content generation")
    print("   • Track Instagram automation steps")
    print()
    
    input("Press Enter to start the full workflow test... ")
    
    success = monitor_full_workflow()
    
    if success:
        print("\n✅ Full workflow test completed successfully!")
        print("🎯 The timeout issue appears to be resolved")
    else:
        print("\n❌ Workflow encountered issues")
        print("🔍 This helps identify where exactly the timeout occurs")
        print("📝 Check the output above for specific error messages")

if __name__ == "__main__":
    main()
