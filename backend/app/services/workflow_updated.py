import asyncio
from app.services.instagram_automation_validated import post_to_instagram

# UPDATED: Use new validated Instagram automation with improved validation
async def run_instagram_automation_with_timeout(content, timeout=300):
    """Run Instagram automation with timeout using validated coordinates and selective VLM validation"""
    try:
        # Use the new validated automation that:
        # - Skips VLM for steps 1-5 (launch -> skip editing) 
        # - Uses simple screen change validation for + button
        # - Re-enables VLM for steps 6-7 (caption -> post confirmation)
        result = await asyncio.wait_for(
            asyncio.to_thread(post_to_instagram, content), 
            timeout
        )
        return result
    except asyncio.TimeoutError:
        return {
            "success": False, 
            "error": f"Instagram automation timed out after {timeout} seconds",
            "timeout": True
        }
