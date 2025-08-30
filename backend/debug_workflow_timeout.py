#!/usr/bin/env python3
"""
Workflow Timeout Diagnostic Script
==================================

This script tests the entire Instagram automation workflow to identify
where the timeout is occurring and measure execution times for each stage.
"""

import asyncio
import time
import sys
import os
import requests
import json
from datetime import datetime
import traceback

# Add the app directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

# Import our services
try:
    from app.services.llm_service import get_llm_response
    from app.services.instagram_automation_validated import post_to_instagram, get_instagram_automation_status
    from app.services.vlm_service_updated import is_instagram_post_creation_screen
    from app.config import API_TIMEOUT, VLM_TIMEOUT, INSTAGRAM_WORKFLOW_TIMEOUT
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Make sure you're running this script from the backend directory")
    sys.exit(1)

class WorkflowDiagnostics:
    def __init__(self):
        self.test_query = "AI and automation trends in 2024"
        self.start_time = None
        self.stage_times = {}
        self.errors = []
        
    def log(self, message, level="INFO"):
        """Log message with timestamp"""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        print(f"[{timestamp}] [{level}] {message}")
        
    def start_stage(self, stage_name):
        """Start timing a stage"""
        self.log(f"🔄 Starting stage: {stage_name}")
        self.stage_times[stage_name] = {"start": time.time()}
        
    def end_stage(self, stage_name, success=True):
        """End timing a stage"""
        if stage_name in self.stage_times:
            duration = time.time() - self.stage_times[stage_name]["start"]
            self.stage_times[stage_name]["duration"] = duration
            self.stage_times[stage_name]["success"] = success
            
            status = "✅" if success else "❌"
            self.log(f"{status} Stage '{stage_name}' completed in {duration:.2f}s")
        
    def test_configuration(self):
        """Test configuration and imports"""
        self.start_stage("Configuration Check")
        
        try:
            self.log(f"API_TIMEOUT: {API_TIMEOUT}s")
            self.log(f"VLM_TIMEOUT: {VLM_TIMEOUT}s") 
            self.log(f"INSTAGRAM_WORKFLOW_TIMEOUT: {INSTAGRAM_WORKFLOW_TIMEOUT}s")
            
            # Check environment variables
            anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
            if not anthropic_key or anthropic_key.startswith("your_"):
                self.errors.append("ANTHROPIC_API_KEY not properly configured")
                
            self.end_stage("Configuration Check", len(self.errors) == 0)
            return len(self.errors) == 0
            
        except Exception as e:
            self.errors.append(f"Configuration error: {str(e)}")
            self.end_stage("Configuration Check", False)
            return False
    
    def test_device_connection(self):
        """Test mobile device connection"""
        self.start_stage("Device Connection")
        
        try:
            status = get_instagram_automation_status()
            
            self.log(f"Device connected: {status.get('device_connected', False)}")
            self.log(f"Workflow ready: {status.get('workflow_ready', False)}")
            self.log(f"Devices found: {status.get('devices', [])}")
            
            success = status.get('workflow_ready', False)
            if not success:
                self.errors.append("Mobile device not connected or workflow not ready")
                
            self.end_stage("Device Connection", success)
            return success
            
        except Exception as e:
            error_msg = f"Device connection error: {str(e)}"
            self.errors.append(error_msg)
            self.log(error_msg, "ERROR")
            self.log(traceback.format_exc(), "DEBUG")
            self.end_stage("Device Connection", False)
            return False
    
    def test_llm_service(self):
        """Test LLM content generation"""
        self.start_stage("LLM Content Generation")
        
        try:
            self.log(f"Generating content for query: '{self.test_query}'")
            content = get_llm_response(self.test_query, "instagram")
            
            if content and len(content) > 10:
                self.log(f"✅ Generated content ({len(content)} chars): {content[:100]}...")
                self.generated_content = content
                self.end_stage("LLM Content Generation", True)
                return True
            else:
                error_msg = f"LLM generated insufficient content: '{content}'"
                self.errors.append(error_msg)
                self.log(error_msg, "ERROR")
                self.end_stage("LLM Content Generation", False)
                return False
                
        except Exception as e:
            error_msg = f"LLM service error: {str(e)}"
            self.errors.append(error_msg)
            self.log(error_msg, "ERROR")
            self.log(traceback.format_exc(), "DEBUG")
            self.end_stage("LLM Content Generation", False)
            return False
    
    def test_instagram_automation(self):
        """Test Instagram automation (the likely timeout culprit)"""
        self.start_stage("Instagram Automation")
        
        if not hasattr(self, 'generated_content'):
            self.generated_content = "Test post from Drizz AI Automation! This post was created automatically using AI content generation and mobile device control. #AI #Automation #DrizzAI #Testing"
        
        try:
            self.log(f"Starting Instagram automation with content: {self.generated_content[:50]}...")
            
            # This is likely where the timeout occurs
            result = post_to_instagram(self.generated_content)
            
            if result.get("success"):
                self.log(f"✅ Instagram automation successful!")
                self.log(f"Steps completed: {result.get('steps_completed', 'unknown')}")
                self.log(f"Screenshots: {len(result.get('screenshots', []))}")
                self.automation_result = result
                self.end_stage("Instagram Automation", True)
                return True
            else:
                error_msg = f"Instagram automation failed: {result.get('error', 'Unknown error')}"
                self.errors.append(error_msg)
                self.log(error_msg, "ERROR")
                self.end_stage("Instagram Automation", False)
                return False
                
        except Exception as e:
            error_msg = f"Instagram automation error: {str(e)}"
            self.errors.append(error_msg)
            self.log(error_msg, "ERROR")
            self.log(traceback.format_exc(), "DEBUG")
            self.end_stage("Instagram Automation", False)
            return False
    
    def test_api_endpoints(self):
        """Test API endpoint responsiveness"""
        self.start_stage("API Endpoints Test")
        
        base_url = "http://127.0.0.1:8000"
        endpoints = [
            ("/", "GET", "Root endpoint"),
            ("/automation/status", "GET", "Automation status"),
            ("/workflow/n8n-status", "GET", "N8N status")
        ]
        
        all_success = True
        
        for endpoint, method, description in endpoints:
            try:
                self.log(f"Testing {method} {endpoint} - {description}")
                start = time.time()
                
                if method == "GET":
                    response = requests.get(f"{base_url}{endpoint}", timeout=10)
                
                duration = time.time() - start
                
                if response.status_code == 200:
                    self.log(f"✅ {endpoint} responded in {duration:.2f}s")
                else:
                    self.log(f"❌ {endpoint} returned status {response.status_code}")
                    all_success = False
                    
            except Exception as e:
                self.log(f"❌ {endpoint} error: {str(e)}")
                all_success = False
        
        self.end_stage("API Endpoints Test", all_success)
        return all_success
    
    def test_workflow_sequence(self, skip_automation=False):
        """Test the complete workflow sequence"""
        self.log("🚀 Starting complete workflow diagnostic")
        self.start_time = time.time()
        
        # Stage 1: Configuration
        if not self.test_configuration():
            self.log("❌ Configuration check failed, stopping", "ERROR")
            return False
        
        # Stage 2: API Endpoints
        self.test_api_endpoints()  # Non-blocking
        
        # Stage 3: Device Connection
        if not self.test_device_connection():
            self.log("⚠️ Device not connected, will test other components", "WARNING")
        
        # Stage 4: LLM Service
        if not self.test_llm_service():
            self.log("❌ LLM service failed, stopping", "ERROR")
            return False
            
        # Stage 5: Instagram Automation (likely timeout source)
        if not skip_automation:
            success = self.test_instagram_automation()
            if not success:
                self.log("❌ Instagram automation failed", "ERROR")
                return False
        else:
            self.log("⚠️ Skipping Instagram automation as requested", "WARNING")
        
        total_duration = time.time() - self.start_time
        self.log(f"🏁 Complete workflow test finished in {total_duration:.2f}s")
        
        return len(self.errors) == 0
    
    def print_summary(self):
        """Print diagnostic summary"""
        print("\n" + "="*60)
        print("📊 WORKFLOW DIAGNOSTIC SUMMARY")
        print("="*60)
        
        total_duration = time.time() - self.start_time if self.start_time else 0
        print(f"Total execution time: {total_duration:.2f}s")
        print()
        
        print("📈 STAGE TIMINGS:")
        for stage, data in self.stage_times.items():
            status = "✅" if data.get("success", False) else "❌"
            duration = data.get("duration", 0)
            print(f"  {status} {stage:<25} {duration:>6.2f}s")
        
        if self.errors:
            print(f"\n❌ ERRORS FOUND ({len(self.errors)}):")
            for i, error in enumerate(self.errors, 1):
                print(f"  {i}. {error}")
        else:
            print("\n✅ NO ERRORS FOUND")
        
        print("\n🔍 TIMEOUT ANALYSIS:")
        automation_time = self.stage_times.get("Instagram Automation", {}).get("duration", 0)
        if automation_time > 120:
            print(f"  ⚠️ Instagram automation took {automation_time:.2f}s (>2min)")
            print(f"  📝 This explains the 120s timeout issue!")
        elif automation_time > 60:
            print(f"  ⚠️ Instagram automation took {automation_time:.2f}s (>1min)")
            print(f"  📝 Getting close to timeout territory")
        else:
            print(f"  ✅ Instagram automation completed in {automation_time:.2f}s")
        
        print("\n💡 RECOMMENDATIONS:")
        if automation_time > 120:
            print("  • Increase frontend timeout to at least 300s (5 minutes)")
            print("  • Implement polling mechanism for long operations")
            print("  • Add progress indicators to show workflow is active")
        elif len(self.errors) > 0:
            print("  • Fix the identified errors before addressing timeouts")
            print("  • Verify device connection and API keys")
        else:
            print("  • Workflow appears to be functioning correctly")
            print("  • Timeout may be intermittent or load-dependent")
        
        print("="*60)

def main():
    """Main diagnostic function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Diagnose Instagram workflow timeout issues")
    parser.add_argument("--skip-automation", action="store_true", 
                       help="Skip Instagram automation test (for safety)")
    parser.add_argument("--quick", action="store_true",
                       help="Run quick tests only")
    
    args = parser.parse_args()
    
    diagnostics = WorkflowDiagnostics()
    
    try:
        if args.quick:
            # Quick tests only
            diagnostics.test_configuration()
            diagnostics.test_api_endpoints()
            diagnostics.test_device_connection()
            diagnostics.test_llm_service()
        else:
            # Full workflow test
            diagnostics.test_workflow_sequence(skip_automation=args.skip_automation)
        
        diagnostics.print_summary()
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Diagnostic interrupted by user")
        diagnostics.print_summary()
        
    except Exception as e:
        print(f"\n\n💥 Unexpected error during diagnostics: {e}")
        print(traceback.format_exc())
        diagnostics.print_summary()

if __name__ == "__main__":
    main()
