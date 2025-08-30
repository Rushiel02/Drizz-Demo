from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routes import automation, llm, vlm, workflow, instagram
import os

app = FastAPI(
    title="Drizz Demo API", 
    version="1.0.0",
    description="Research Generation + Social Media Automation API"
)

# CORS setup for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(workflow.router, prefix="/workflow", tags=["Workflow"])
app.include_router(automation.router, prefix="/automation", tags=["Automation"])
app.include_router(instagram.router, prefix="/instagram", tags=["Instagram"])
app.include_router(llm.router, prefix="/llm", tags=["LLM"])
app.include_router(vlm.router, prefix="/vlm", tags=["VLM"])

# Mount static files for screenshots AFTER routes to avoid conflicts
screenshot_dir = "temp_screenshots"
if not os.path.exists(screenshot_dir):
    os.makedirs(screenshot_dir)
app.mount("/screenshots", StaticFiles(directory=screenshot_dir), name="screenshots")

@app.get("/")
def root():
    return {
        "message": "Drizz Demo Backend API is running!",
        "version": "1.0.0",
        "endpoints": {
            "workflow": "/workflow/start",
            "llm": "/llm/ask",
            "automation": "/automation/start",
            "instagram": "/instagram/post",
            "vlm": "/vlm/analyze",
            "docs": "/docs"
        },
        "new_features": {
            "validated_instagram_automation": "/instagram/post",
            "instagram_status": "/instagram/status",
            "validated_coordinates": "/instagram/coordinates"
        }
    }
