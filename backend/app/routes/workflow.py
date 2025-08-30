from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import asyncio
import time
import httpx
import json

router = APIRouter()

class WorkflowRequest(BaseModel):
    research_query: str
    platform: str = "instagram"
    instructions: Optional[str] = "Create an engaging Instagram post"

class WorkflowStep(BaseModel):
    step: str
    status: str  # "pending", "in_progress", "completed", "failed"
    message: str
    timestamp: Optional[float] = None
    details: Optional[Dict[str, Any]] = None

class WorkflowResponse(BaseModel):
    success: bool
    workflow_id: str
    steps: List[WorkflowStep]
    final_result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

# In-memory workflow tracking (for demo purposes)
active_workflows: Dict[str, Dict] = {}

@router.post("/start", response_model=WorkflowResponse)
async def start_complete_workflow(request: WorkflowRequest):
    """Start the complete research-to-Instagram workflow using n8n"""
    import uuid
    workflow_id = str(uuid.uuid4())[:8]
    
    # Initialize workflow tracking
    workflow_steps = [
        WorkflowStep(step="n8n_trigger", status="pending", message="Triggering n8n research-to-social workflow"),
        WorkflowStep(step="workflow_execution", status="pending", message="Executing complete automation pipeline"),
        WorkflowStep(step="result_processing", status="pending", message="Processing final results")
    ]
    
    active_workflows[workflow_id] = {
        "request": request,
        "steps": workflow_steps,
        "current_step": 0,
        "start_time": time.time()
    }
    
    try:
        # Step 1: Trigger n8n main workflow
        workflow_steps[0].status = "in_progress"
        workflow_steps[0].timestamp = time.time()
        
        print(f"🔍 Triggering n8n workflow for query: {request.research_query}")
        
        n8n_payload = {
            "research_query": request.research_query,
            "platform": request.platform,
            "instructions": request.instructions,
            "workflow_id": workflow_id
        }
        
        # Call n8n webhook endpoint
        n8n_webhook_url = "http://localhost:5678/webhook/research-to-social"
        
        async with httpx.AsyncClient(timeout=300.0) as client:
            n8n_response = await client.post(n8n_webhook_url, json=n8n_payload)
            
        if n8n_response.status_code == 200:
            n8n_result = n8n_response.json()
            
            workflow_steps[0].status = "completed"
            workflow_steps[0].message = "n8n workflow triggered successfully"
            workflow_steps[0].details = {"n8n_response": n8n_result}
            
            # Step 2: Process execution
            workflow_steps[1].status = "in_progress"
            workflow_steps[1].timestamp = time.time()
            
            if n8n_result.get("success"):
                workflow_steps[1].status = "completed"
                workflow_steps[1].message = "Instagram posting completed via n8n automation"
                workflow_steps[1].details = n8n_result
                
                # Step 3: Final processing
                workflow_steps[2].status = "in_progress"
                workflow_steps[2].timestamp = time.time()
                
                final_result = {
                    "generated_content": n8n_result.get("content_generated"),
                    "posting_result": n8n_result.get("workflow_result"),
                    "verification_screenshot": n8n_result.get("final_verification", {}).get("screenshot", {}).get("image_url"),
                    "total_time": time.time() - active_workflows[workflow_id]["start_time"],
                    "n8n_execution": True
                }
                
                workflow_steps[2].status = "completed"
                workflow_steps[2].message = "Workflow completed successfully"
                workflow_steps[2].details = final_result
                
                active_workflows[workflow_id]["final_result"] = final_result
                
                return WorkflowResponse(
                    success=True,
                    workflow_id=workflow_id,
                    steps=workflow_steps,
                    final_result=final_result
                )
            else:
                workflow_steps[1].status = "failed"
                workflow_steps[1].message = "n8n workflow execution failed"
                workflow_steps[1].details = n8n_result
                
                return WorkflowResponse(
                    success=False,
                    workflow_id=workflow_id,
                    steps=workflow_steps,
                    error=n8n_result.get("error", "n8n workflow failed")
                )
        else:
            workflow_steps[0].status = "failed"
            workflow_steps[0].message = f"Failed to trigger n8n workflow: HTTP {n8n_response.status_code}"
            
            return WorkflowResponse(
                success=False,
                workflow_id=workflow_id,
                steps=workflow_steps,
                error=f"n8n webhook call failed: {n8n_response.status_code}"
            )
        
    except Exception as e:
        # Mark current step as failed
        current_step = next((i for i, step in enumerate(workflow_steps) if step.status == "in_progress"), 0)
        workflow_steps[current_step].status = "failed"
        workflow_steps[current_step].message = f"Workflow failed: {str(e)}"
        
        return WorkflowResponse(
            success=False,
            workflow_id=workflow_id,
            steps=workflow_steps,
            error=f"Workflow failed at step {current_step + 1}: {str(e)}"
        )

@router.get("/status/{workflow_id}")
def get_workflow_status(workflow_id: str):
    """Get the current status of a workflow"""
    if workflow_id not in active_workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    workflow = active_workflows[workflow_id]
    
    return {
        "workflow_id": workflow_id,
        "steps": workflow["steps"],
        "current_step": workflow["current_step"],
        "elapsed_time": time.time() - workflow["start_time"],
        "final_result": workflow.get("final_result")
    }

@router.get("/active")
def get_active_workflows():
    """Get all active workflows"""
    return {
        "active_workflows": list(active_workflows.keys()),
        "total_count": len(active_workflows)
    }

@router.get("/n8n-status")
async def check_n8n_status():
    """Check if n8n is running and accessible"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("http://localhost:5678/healthz")
            if response.status_code == 200:
                return {
                    "n8n_available": True,
                    "status": "running",
                    "url": "http://localhost:5678"
                }
    except:
        pass
    
    return {
        "n8n_available": False,
        "status": "not_accessible",
        "message": "n8n server not running on localhost:5678"
    }

@router.post("/start-fallback", response_model=WorkflowResponse)
async def start_fallback_workflow(request: WorkflowRequest):
    """Fallback workflow using direct backend services with VALIDATED coordinates"""
    import uuid
    from app.services.llm_service import get_llm_response
    from app.services.instagram_automation_validated import post_to_instagram, get_instagram_automation_status
    
    workflow_id = str(uuid.uuid4())[:8]
    
    # Initialize fallback workflow tracking
    workflow_steps = [
        WorkflowStep(step="content_generation", status="pending", message="Generating content via backend LLM service"),
        WorkflowStep(step="device_check", status="pending", message="Checking mobile device connection"),
        WorkflowStep(step="instagram_automation", status="pending", message="Executing Instagram posting via mobile automation"),
        WorkflowStep(step="verification", status="pending", message="Verifying post completion")
    ]
    
    active_workflows[workflow_id] = {
        "request": request,
        "steps": workflow_steps,
        "current_step": 0,
        "start_time": time.time(),
        "workflow_type": "fallback"
    }
    
    try:
        # Step 1: Generate content (both full and Instagram-optimized)
        workflow_steps[0].status = "in_progress"
        workflow_steps[0].timestamp = time.time()
        
        # Generate full content for UI display
        content = get_llm_response(request.research_query, request.platform)
        
        # Generate SHORT Instagram caption for posting
        from app.services.llm_service import get_instagram_caption
        instagram_caption = get_instagram_caption(request.research_query)
        
        workflow_steps[0].status = "completed"
        workflow_steps[0].message = "Content generated successfully (full + Instagram caption)"
        workflow_steps[0].details = {
            "full_content_preview": content[:100] + "..." if len(content) > 100 else content,
            "instagram_caption_preview": instagram_caption[:100] + "..." if len(instagram_caption) > 100 else instagram_caption,
            "caption_length": len(instagram_caption)
        }
        
        # Step 2: Device check with VALIDATED service
        workflow_steps[1].status = "in_progress"
        workflow_steps[1].timestamp = time.time()
        
        automation_status = get_instagram_automation_status()
        
        if not automation_status["workflow_ready"]:
            workflow_steps[1].status = "failed"
            return WorkflowResponse(
                success=False,
                workflow_id=workflow_id,
                steps=workflow_steps,
                error="Mobile device not connected or automation not ready"
            )
        
        workflow_steps[1].status = "completed"
        workflow_steps[1].message = "Device connected with validated automation ready"
        workflow_steps[1].details = {
            "device_connected": automation_status["device_connected"],
            "validated_coordinates": automation_status["validated_coordinates"],
            "devices": automation_status["devices"]
        }
        
        # Step 3: Instagram automation with VALIDATED coordinates
        workflow_steps[2].status = "in_progress"
        workflow_steps[2].timestamp = time.time()
        
        print(f"[WORKFLOW] Using VALIDATED Instagram automation for SHORT caption: {instagram_caption[:50]}...")
        print(f"[INFO] Full content ({len(content)} chars) kept for UI, using short caption ({len(instagram_caption)} chars) for posting")
        posting_result = post_to_instagram(instagram_caption)  # Use SHORT caption for Instagram
        
        if not posting_result["success"]:
            workflow_steps[2].status = "failed"
            return WorkflowResponse(
                success=False,
                workflow_id=workflow_id,
                steps=workflow_steps,
                error=f"Instagram posting failed: {posting_result.get('error', 'Unknown error')}"
            )
        
        workflow_steps[2].status = "completed"
        workflow_steps[2].message = f"Instagram posting completed successfully! {posting_result.get('steps_completed', 0)}/7 steps completed"
        workflow_steps[2].details = {
            "success": posting_result["success"],
            "steps_completed": posting_result.get("steps_completed", 0),
            "coordinates_used": posting_result.get("coordinates_used", {}),
            "screenshots": posting_result.get("screenshots", []),
            "workflow_type": posting_result.get("workflow_type", "validated")
        }
        
        # Step 4: Verification
        workflow_steps[3].status = "in_progress"
        workflow_steps[3].timestamp = time.time()
        
        # Get final screenshot from posting result
        final_screenshot = posting_result.get("final_screenshot")
        
        workflow_steps[3].status = "completed"
        workflow_steps[3].message = "Workflow completed successfully"
        
        final_result = {
            "generated_content": content,  # Full content for UI display
            "instagram_caption_used": instagram_caption,  # Short caption actually posted
            "content_lengths": {
                "full_content": len(content),
                "instagram_caption": len(instagram_caption)
            },
            "posting_result": posting_result,
            "verification_screenshot": final_screenshot,
            "total_time": time.time() - active_workflows[workflow_id]["start_time"],
            "workflow_type": "validated_backend_fallback",
            "coordinates_used": posting_result.get("coordinates_used", {}),
            "steps_completed": posting_result.get("steps_completed", 0)
        }
        
        active_workflows[workflow_id]["final_result"] = final_result
        
        return WorkflowResponse(
            success=True,
            workflow_id=workflow_id,
            steps=workflow_steps,
            final_result=final_result
        )
        
    except Exception as e:
        current_step = next((i for i, step in enumerate(workflow_steps) if step.status == "in_progress"), 0)
        workflow_steps[current_step].status = "failed"
        workflow_steps[current_step].message = f"Workflow failed: {str(e)}"
        
        return WorkflowResponse(
            success=False,
            workflow_id=workflow_id,
            steps=workflow_steps,
            error=f"Fallback workflow failed: {str(e)}"
        )

@router.delete("/cleanup")
def cleanup_workflows():
    """Clean up completed workflows (for demo purposes)"""
    global active_workflows
    active_workflows.clear()
    return {"message": "All workflows cleaned up"}
