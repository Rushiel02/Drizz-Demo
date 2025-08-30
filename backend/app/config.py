import os
from dotenv import load_dotenv

# Load environment variables from main .env file only
load_dotenv()  # Load .env as the unified configuration

# Anthropic Configuration (Primary API)
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# DSPy Configuration (Claude only)
DSPY_MODEL_TYPE = os.getenv("DSPY_MODEL_TYPE", "anthropic")
DSPY_MODEL_NAME = os.getenv("DSPY_MODEL_NAME", "claude-3-haiku-20240307")

# API Configuration
API_TIMEOUT = 300  # Increased for Instagram automation workflow (5 minutes)
MAX_TOKENS = 1000
VLM_TIMEOUT = 120  # Special longer timeout for VLM analysis
INSTAGRAM_WORKFLOW_TIMEOUT = 300  # Special timeout for Instagram automation

# DSPy Optimization Settings
DSPY_CACHE_DIR = "dspy_cache"
DSPY_OPTIMIZE = os.getenv("DSPY_OPTIMIZE", "true").lower() == "true"

# VLM Configuration (Anthropic Claude Vision)
VLM_PROVIDER = os.getenv("VLM_PROVIDER", "anthropic")
VLM_MODEL = os.getenv("VLM_MODEL", "claude-3-haiku-20240307")  # Use Claude 3 Haiku for vision (working model)
VLM_MAX_TOKENS = int(os.getenv("VLM_MAX_TOKENS", "1000"))

# Mobile Automation Configuration
ADB_HOST = os.getenv("ADB_HOST", "127.0.0.1")
ADB_PORT = int(os.getenv("ADB_PORT", "5037"))
DEVICE_ID = os.getenv("DEVICE_ID", "")  # Specific device ID if multiple devices

# ADB Path Configuration
ADB_PATH = os.getenv("ADB_PATH", "adb")  # Default to 'adb' (assumes it's in PATH)
ADB_EXECUTABLE = ADB_PATH

# Instagram Automation Settings
INSTAGRAM_PACKAGE = "com.instagram.android"
SCREENSHOT_PATH = "temp_screenshots"
ACTION_DELAY = float(os.getenv("ACTION_DELAY", "2.0"))  # Delay between actions in seconds

# OCR Configuration
OCR_ENGINE = os.getenv("OCR_ENGINE", "easyocr")  # easyocr, tesseract
OCR_LANGUAGES = os.getenv("OCR_LANGUAGES", "en").split(",")

# n8n Configuration (for later)
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "")

# File Storage
TEMP_FILES_DIR = os.getenv("TEMP_FILES_DIR", "temp_files")
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB", "10"))