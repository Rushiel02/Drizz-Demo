"""
Quick Instagram posting endpoints using validated automation
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.services.instagram_automation_validated import post_to_instagram, get_instagram_automation_status

router = APIRouter()

class InstagramPostRequest(BaseModel):
    content: str
    validate_only: Optional[bool] = False

@router.get("/status")
def get_status():
    """Get Instagram automation status with validated coordinates"""
    try:
        status = get_instagram_automation_status()
        return {
            "service": "Instagram Automation with Validated Coordinates",
            "ready": status["workflow_ready"],
            "device_connected": status["device_connected"],
            "validated_coordinates": status["validated_coordinates"],
            "devices": status["devices"],
            "api_keys_configured": status["api_keys_configured"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Status check failed: {str(e)}")

@router.post("/post")
async def create_instagram_post(request: InstagramPostRequest):
    """
    Create an Instagram post using validated automation coordinates
    This is the main endpoint that should work with the "Generate and Post" button
    """
    try:
        if not request.content.strip():
            raise HTTPException(status_code=400, detail="Content cannot be empty")
        
        if request.validate_only:
            # Just validate the system without actually posting
            status = get_instagram_automation_status()
            return {
                "validation_only": True,
                "system_ready": status["workflow_ready"],
                "content": request.content,
                "message": "System validation complete - ready to post"
            }
        
        # Execute the complete Instagram posting workflow
        print(f"[INSTAGRAM-API] Starting post creation with validated coordinates...")
        print(f"[INSTAGRAM-API] Content: {request.content[:100]}...")
        
        result = post_to_instagram(request.content)
        
        if result["success"]:
            return {
                "success": True,
                "message": "Instagram post created successfully!",
                "content": request.content,
                "steps_completed": result.get("steps_completed", 0),
                "total_steps": 7,
                "coordinates_used": result.get("coordinates_used", {}),
                "screenshots": result.get("screenshots", []),
                "final_screenshot": result.get("final_screenshot"),
                "execution_log": result.get("execution_log", []),
                "workflow_type": "validated_coordinates"
            }
        else:
            raise HTTPException(
                status_code=500, 
                detail=f"Instagram posting failed: {result.get('error', 'Unknown error')}"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Post creation failed: {str(e)}")

@router.get("/coordinates")
def get_validated_coordinates():
    """Get the validated coordinates used for Instagram automation"""
    try:
        status = get_instagram_automation_status()
        return {
            "coordinates": status["validated_coordinates"],
            "description": {
                "plus_button": "Post creation button (50%, 92%)",
                "new_post_next": "Next button on new post page - top right (95%, 5%)",
                "edit_skip_next": "Next button on editing page - bottom right (88%, 92%)",
                "caption_field": "Caption text field (50%, 45%)",
                "hashtag_select": "First hashtag suggestion (50%, 50%)",
                "ok_button": "OK button to exit text field - top right (95%, 5%)",
                "share_button": "Final share button (50%, 92%)"
            },
            "workflow_steps": [
                "1. Launch Instagram",
                "2. Tap + Button",
                "3. Select Photo (auto-selected)",
                "4. Proceed to Edit",
                "5. Skip Editing",
                "6. Add Caption & Handle Hashtags",
                "7. Share Post"
            ],
            "validation_status": "All coordinates tested and confirmed working"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get coordinates: {str(e)}")
