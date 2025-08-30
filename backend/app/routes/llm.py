from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.llm_service import get_llm_response, get_service_status as get_llm_service_status, get_instagram_caption
from app.services.workflow_updated import run_instagram_automation_with_timeout
import asyncio
import uuid
import time
from typing import Dict, Any

router = APIRouter()

# In-memory workflow tracking
# Structure:
# workflow_status_store[workflow_id] = {
#   status: "in_progress" | "completed" | "failed",
#   steps: [ {step, status, message}, ... ],
#   llm_content: str | None,
#   workflow_result: dict | None,
#   started_at: float,
#   finished_at: float | None
# }
workflow_status_store: Dict[str, Dict[str, Any]] = {}

class QueryRequest(BaseModel):
    query: str
    platform: str = "instagram"

class InstagramWorkflowRequest(BaseModel):
    research_query: str
    platform: str = "instagram"

@router.post("/ask")
def ask_llm(request: QueryRequest):
    """Basic LLM query endpoint for testing"""
    try:
        response_content = get_llm_response(request.query, request.platform)
        service_status = get_llm_service_status()
        
        return {
            "response": response_content,
            "service_used": service_status.get("preferred_service", "Unknown"),
            "success": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM request failed: {str(e)}")

@router.post("/instagram-caption")
def generate_instagram_caption(request: QueryRequest):
    """Generate SHORT Instagram caption optimized for posting"""
    try:
        # Generate both full content and Instagram caption for comparison
        full_content = get_llm_response(request.query, request.platform)
        instagram_caption = get_instagram_caption(request.query)
        service_status = get_llm_service_status()
        
        return {
            "success": True,
            "full_content": full_content,
            "instagram_caption": instagram_caption,
            "content_lengths": {
                "full_content": len(full_content),
                "instagram_caption": len(instagram_caption)
            },
            "service_used": service_status.get("preferred_service", "Unknown"),
            "caption_ready_for_posting": len(instagram_caption) <= 500
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Instagram caption generation failed: {str(e)}")

@router.post("/instagram-workflow")
async def start_instagram_posting(request: InstagramWorkflowRequest):
    """Start workflow: generate LLM content and run Instagram automation in background.
    Returns: workflow_id for polling.
    """
    try:
        workflow_id = str(uuid.uuid4())
        workflow_status_store[workflow_id] = {
            "status": "in_progress",
            "steps": [
                {"step": "generate_content", "status": "pending", "message": None},
                {"step": "instagram_automation", "status": "pending", "message": None}
            ],
            "llm_content": None,
            "workflow_result": None,
            "started_at": time.time(),
            "finished_at": None,
            "error": None
        }

        async def run_workflow_bg(wid: str, query: str, platform: str):
            try:
                # Step 1: Generate LLM content (both full and Instagram-optimized)
                workflow_status_store[wid]["steps"][0]["status"] = "in_progress"
                workflow_status_store[wid]["steps"][0]["message"] = "Generating content via LLM (full + Instagram caption)"
                
                # Generate full content for UI display
                llm_content = await asyncio.to_thread(get_llm_response, query, platform)
                
                # Generate SHORT Instagram caption for posting
                instagram_caption = await asyncio.to_thread(get_instagram_caption, query)
                
                # Store full content for UI display
                workflow_status_store[wid]["llm_content"] = llm_content
                workflow_status_store[wid]["instagram_caption"] = instagram_caption
                workflow_status_store[wid]["content_lengths"] = {
                    "full_content": len(llm_content),
                    "instagram_caption": len(instagram_caption)
                }
                
                workflow_status_store[wid]["steps"][0]["status"] = "completed"
                workflow_status_store[wid]["steps"][0]["message"] = f"Content generated (full: {len(llm_content)} chars, Instagram: {len(instagram_caption)} chars)"

                # Step 2: Run Instagram automation with SHORT caption
                workflow_status_store[wid]["steps"][1]["status"] = "in_progress"
                workflow_status_store[wid]["steps"][1]["message"] = "Running Instagram automation with optimized caption"
                
                print(f"[LLM-WORKFLOW] Using SHORT Instagram caption for posting: {instagram_caption[:50]}...")
                print(f"[INFO] Full content ({len(llm_content)} chars) stored for UI, using short caption ({len(instagram_caption)} chars) for posting")
                
                # Use SHORT caption for Instagram automation instead of full content
                automation_result = await run_instagram_automation_with_timeout(instagram_caption, timeout=300)
                workflow_status_store[wid]["workflow_result"] = automation_result

                if automation_result.get("success"):
                    workflow_status_store[wid]["steps"][1]["status"] = "completed"
                    workflow_status_store[wid]["status"] = "completed"
                    workflow_status_store[wid]["steps"][1]["message"] = "Automation completed successfully"
                else:
                    workflow_status_store[wid]["steps"][1]["status"] = "failed"
                    workflow_status_store[wid]["status"] = "failed"
                    workflow_status_store[wid]["steps"][1]["message"] = automation_result.get("error", "Automation failed")

            except Exception as e:
                workflow_status_store[wid]["status"] = "failed"
                workflow_status_store[wid]["error"] = str(e)
                workflow_status_store[wid]["steps"][0]["status"] = workflow_status_store[wid]["steps"][0]["status"] or "failed"
                workflow_status_store[wid]["steps"][1]["status"] = "failed"
                workflow_status_store[wid]["steps"][1]["message"] = str(e)
            finally:
                workflow_status_store[wid]["finished_at"] = time.time()

        # Fire-and-forget background task
        asyncio.create_task(run_workflow_bg(workflow_id, request.research_query, request.platform))

        return {"success": True, "workflow_id": workflow_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start workflow: {str(e)}")


@router.get("/workflow/status/{workflow_id}")
def get_workflow_status(workflow_id: str):
    """Return current stored workflow status for polling in frontend."""
    if workflow_id not in workflow_status_store:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow_status_store[workflow_id]


@router.get("/workflow/result/{workflow_id}")
def get_workflow_result(workflow_id: str):
    """Return final workflow result if completed, else indicate status."""
    if workflow_id not in workflow_status_store:
        raise HTTPException(status_code=404, detail="Workflow not found")
    entry = workflow_status_store[workflow_id]
    if entry["status"] != "completed":
        return {"success": False, "status": entry["status"], "message": "Workflow not completed yet", "entry": entry}
    return {"success": True, "llm_content": entry["llm_content"], "workflow_result": entry["workflow_result"]}
