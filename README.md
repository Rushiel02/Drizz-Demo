# 🚀 Drizz AI Automation Project

## 📌 Overview
This project demonstrates an integrated AI automation system that connects desktop and mobile applications. It combines **LLM content generation**, **VLM screen analysis**, and **mobile automation** to create Instagram posts automatically from research queries.

### 🎯 User Flow
1. **Input**: Enter research query in desktop app
2. **Processing**: LLM generates Instagram-ready content
3. **Automation**: Mobile automation posts content to Instagram
4. **Tracking**: Real-time progress updates throughout the process

---

# 📂 Project Structure

```
Drizz-demo/
├── README.md
├── .gitignore
│
├── backend/                                        # FastAPI backend
│   ├── requirements.txt
│   ├── .env.template
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py                               # Environment configuration
│   │   ├── main.py                                 # FastAPI entry point
│   │   ├── dspy_modules.py                         # DSPy integration
│   │   ├── routes/                                 # API endpoints
│   │   │   ├── __init__.py
│   │   │   ├── automation.py
│   │   │   ├── instagram.py
│   │   │   ├── llm.py                              # LLM workflow routes
│   │   │   ├── vlm.py                              # Vision analysis routes
│   │   │   └── workflow.py                         # n8n workflow routes
│   │   └── services/                               # Core services
│   │       ├── __init__.py
│   │       ├── llm_service.py                      # Content generation
│   │       ├── vlm_service.py                      # Screen analysis
│   │       ├── instagram_automation_validated.py   # Instagram automation
│   │       └── mobile_automation_direct.py         # Mobile device control
│   ├── temp_screenshots/                           # Screenshot storage
│   └── tests/                                      # Test scripts
│
├── desktop-app/                                    # React frontend
│   ├── package.json
│   ├── package-lock.json
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   ├── public/
│   │   └── index.html
│   └── src/
│       ├── App.jsx                                 # Main React component
│       ├── MinimalWorkflow.jsx                     # Workflow interface
│       ├── api.js                                  # API communication
│       ├── index.js
│       ├── index.css
│       └── App.css
│
└── n8n-flows/                                      # n8n workflow definitions
    ├── .gitkeep
    └── main-research-to-social-workflow-FINAL.json
```

---

## 🚀 Setup Instructions

### **Prerequisites**
- Python 3.8+ installed
- Node.js 16+ and npm installed
- Android Debug Bridge (ADB) installed
- Anthropic API key
- Android device with USB debugging enabled

### **1. Clone Repository**
```bash
git clone <repository-url>
cd Drizz-demo
```

### **2. Backend Setup**
```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.template .env
# Edit .env file with your API keys

# Start backend server
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### **3. Frontend Setup**
```bash
cd desktop-app

# Install dependencies
npm install

# Start development server
npm start
# Application will open at http://localhost:3000
```

### **4. Mobile Device Setup**
```bash
# Enable Developer Options and USB Debugging on Android device
# Connect device via USB cable

# Verify ADB connection
adb devices
# Should show your device in the list

# Install and login to Instagram app on device
# Launch Instagram manually once to ensure it's ready
```

### **5. n8n Integration (Optional)**
```bash
# Install n8n globally
npm install n8n -g

# Start n8n
n8n start
# Access at http://localhost:5678

# Import workflow from n8n-flows/main-research-to-social-workflow-FINAL.json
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

## 🏃 Running the Project

### **Start All Services**

1. **Terminal 1 - Backend:**
```bash
cd backend
venv\Scripts\activate  # Windows
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

2. **Terminal 2 - Frontend:**
```bash
cd desktop-app
npm start
```

3. **Terminal 3 - n8n (Optional):**
```bash
n8n start
```

### **Using the Application**

1. Open browser to `http://localhost:3000`
2. Enter a research query (e.g., "AI automation trends 2024")
3. Click "Start Workflow" 
4. Monitor real-time progress updates
5. View generated content and automation results

### **Verification Steps**

- **Backend Health**: Visit `http://localhost:8000/docs` for API documentation
- **Device Connection**: Run `adb devices` to verify mobile connection
- **Instagram Ready**: Ensure Instagram app is logged in and accessible

---

## 📱 Requirements

### **System Requirements**
- **OS**: Windows 10/11, macOS, or Linux
- **Python**: 3.8 or higher
- **Node.js**: 16.0 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space

### **Mobile Requirements**
- **Android device** with USB debugging enabled
- **Instagram app** installed and logged in
- **ADB drivers** installed on development machine
- **USB cable** for device connection

### **API Keys Required**
- **Anthropic API Key** (for LLM and VLM services)
- **Optional**: OpenAI API key for alternative LLM support
