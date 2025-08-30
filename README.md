# 🚀 Drizz AI Automation Project

## 📌 Overview
This project demonstrates an integrated experience for automating tasks that stretch across a **desktop-only app** and a **mobile-only app**. It combines **Vision AI**, **LLMs**, and **workflow automation** to create seamless cross-platform experiences.

### 🎯 Core Use Case: Research Generation + Social Media Posting
- **Input**: Research query on desktop app
- **Processing**: LLM generates content, VLM guides mobile automation  
- **Output**: Automated Instagram post with real-time progress tracking

---

## 🏗️ Architecture Components

### **Desktop App** (React + Tailwind CSS)
- Real-time workflow progress tracking
- Research query input and content generation
- Live status updates via polling

### **Backend** (FastAPI + Python)
- **LLM Integration**: Anthropic Claude for content generation
- **VLM Integration**: Claude Vision for Instagram UI detection  
- **Mobile Automation**: ADB-based Android device control
- **Real-time Tracking**: In-memory workflow status management

### **Mobile Automation** (Python + ADB)
- Instagram app automation with retry logic
- Coordinate fallback system for reliability
- VLM-validated screen state verification

---

# 📂 Project Structure (Updated)

```
Drizz-demo/
│
├── README.md                                        # Project documentation
├── package-lock.json                               # Root package lock
│
├── automation/                                     # 🤖 Mobile automation
│   └── scripts/
│       ├── mobile_automation.py                   # ✨ Updated with retry logic
│       └── __init__.py
│
├── backend/                                        # 🔧 FastAPI backend
│   ├── requirements.txt
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py                               # Environment configuration
│   │   ├── main.py                                 # FastAPI entry point
│   │   ├── routes/                                 # 🛣️ API endpoints
│   │   │   ├── __init__.py
│   │   │   ├── automation.py
│   │   │   ├── llm.py                              # ✨ Real-time workflow tracking
│   │   │   ├── vlm.py
│   │   │   └── workflow.py
│   │   ├── services/                               # 🧠 Core services
│   │   │   ├── __init__.py
│   │   │   ├── llm_service.py
│   │   │   ├── vlm_service.py                      # Original VLM service
│   │   │   ├── vlm_service_updated.py              # ✨ Lightweight Instagram detection
│   │   │   └── workflow_updated.py                 # ✨ Timeout handling
│   │   └── utils/
│   │       └── __init__.py
│   ├── temp_screenshots/                           # Screenshot storage
│   └── visio/                                      # Python virtual environment
│
├── desktop-app/                                    # 💻 React frontend
│   ├── package.json                                # ✨ Added proxy configuration
│   ├── package-lock.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   ├── public/
│   │   ├── favicon.ico
│   │   ├── index.html
│   │   ├── manifest.json
│   │   └── robots.txt
│   └── src/
│       ├── App.css
│       ├── App.jsx
│       ├── api.js                                  # API communication functions
│       ├── index.css
│       ├── index.js
│       ├── MinimalWorkflow.jsx                     # ✨ Real-time progress tracking
│       ├── VLMTester.jsx
│       ├── reportWebVitals.js
│       └── components/
│
└── n8n-flows/                                      # 🔄 Workflow automation (cleaned)
    ├── .gitkeep
    ├── README.md
    └── main-research-to-social-workflow-FINAL.json # Main workflow only
```

---

## 🚀 Quick Start

### **1. Backend Setup**
```bash
cd backend
# Activate virtual environment
.\visio\Scripts\activate  # Windows
pip install -r requirements.txt

# Set environment variables
export ANTHROPIC_API_KEY="your_anthropic_key"

# Start backend server  
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### **2. Frontend Setup**
```bash
cd desktop-app
npm install
npm start  # Starts on http://localhost:3000
```

### **3. Mobile Device Setup**
```bash
# Enable USB debugging on Android device
# Connect device via USB

# Verify ADB connection
adb devices

# Launch Instagram app manually first time
```

---

## 🔑 Environment Configuration

Create a `.env` file in the `backend/` directory:

```env
# Anthropic API (Primary - Required)
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# VLM Configuration  
VLM_PROVIDER=anthropic
VLM_MODEL=claude-3-haiku-20240307
VLM_MAX_TOKENS=1000

# Mobile Automation
ADB_HOST=127.0.0.1
ADB_PORT=5037
ACTION_DELAY=2.0

# OCR Settings
OCR_ENGINE=easyocr
OCR_LANGUAGES=en
```

---

## 🎯 How It Works

### **Desktop → Backend → Mobile Flow**

1. **User Input**: Enter research query in desktop app
2. **Content Generation**: LLM (Claude) generates Instagram-ready content
3. **Mobile Automation**: 
   - Launch Instagram app
   - Try multiple coordinate attempts for "+" button
   - Validate each attempt with VLM
   - Proceed once post creation screen detected
4. **Real-time Updates**: Frontend polls status every 2 seconds
5. **Results Display**: Shows generated content and automation results

### **Key Features**

✅ **Retry Logic**: Multiple coordinate attempts with VLM validation  
✅ **Real-time Progress**: Live status updates during workflow  
✅ **Error Handling**: Detailed error messages and fallback strategies  
✅ **Clean Architecture**: Modular services with clear separation  
✅ **Development Ready**: Proxy configuration and hot-reload setup  

---

## 🛠 Tech Stack

- **Frontend**: React 19, Tailwind CSS, Axios
- **Backend**: FastAPI, Python 3.13, AsyncIO  
- **AI/ML**: Anthropic Claude (LLM + Vision)
- **Mobile**: ADB, Android Debug Bridge
- **Development**: Hot-reload, proxy configuration
- **Storage**: In-memory workflow tracking

---

## 🔧 API Endpoints

### **Real-time Workflow**
- `POST /llm/instagram-workflow` - Start workflow (returns workflow_id)
- `GET /llm/workflow/status/{workflow_id}` - Poll progress status
- `GET /llm/workflow/result/{workflow_id}` - Get final result

### **Direct Actions** 
- `POST /llm/ask` - Direct LLM query
- `POST /vlm/analyze` - Image analysis
- `POST /automation/start` - Mobile automation trigger

---

## 📱 Mobile Requirements

- **Android device** with USB debugging enabled
- **Instagram app** installed and logged in
- **ADB drivers** installed on development machine
- **USB connection** between device and computer
