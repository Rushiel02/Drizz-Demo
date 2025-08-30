from fastapi import APIRouter
from pydantic import BaseModel
from app.services.instagram_automation_validated import post_to_instagram, get_instagram_automation_status
import asyncio

router = APIRouter()

class AutomationRequest(BaseModel):
    task: str
    platform: str = "instagram"
    content: str = ""

@router.get("/status")
def automation_status():
    """Get detailed automation system status with validated coordinates"""
    try:
        status = get_instagram_automation_status()
        return {
            "status": "Automation service ready with validated coordinates",
            "system_status": status,
            "workflow_ready": status["workflow_ready"],
            "validated_coordinates": status["validated_coordinates"]
        }
    except Exception as e:
        return {
            "status": "Automation service error",
            "error": str(e)
        }

@router.post("/start")
async def start_automation(request: AutomationRequest):
    """Start validated Instagram automation with tested coordinates"""
    try:
        print(f"🎯 Starting VALIDATED Instagram automation with content: {request.content[:100]}...")
        
        # Use the content field for the actual text to post
        content_to_post = request.content if request.content else request.task
        
        if not content_to_post.strip():
            return {
                "success": False,
                "message": "No content provided for posting",
                "error": "Content is required"
            }
        
        # Call the VALIDATED Instagram automation with proven coordinates
        print(f"[API] Using validated automation service for: {request.platform}")
        result = post_to_instagram(content_to_post)
        
        # Enhanced response with detailed information
        return {
            "success": result.get("success", False),
            "message": result.get("message", "Instagram automation completed"),
            "workflow_result": result,
            "task": request.task,
            "platform": request.platform,
            "content_posted": content_to_post,
            "steps_completed": result.get("steps_completed", 0),
            "coordinates_used": result.get("coordinates_used", {}),
            "screenshots": result.get("screenshots", []),
            "execution_log": result.get("execution_log", [])
        }
        
    except Exception as e:
        print(f"❌ Validated automation failed: {str(e)}")
        return {
            "success": False,
            "message": "Automation failed",
            "error": str(e),
            "task": request.task,
            "platform": request.platform
        }
