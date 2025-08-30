# 🤖 Drizz Demo - n8n Automation Workflows

This directory contains comprehensive n8n workflows that orchestrate the complete **Research-to-Social** automation pipeline, integrating LLM research generation, VLM mobile automation, and social media posting.

## 📋 **Workflow Overview**

### 🎯 **Core Workflows**

| Workflow | Purpose | Trigger | Complexity |
|----------|---------|---------|------------|
| **`main-research-to-social-workflow.json`** | Complete end-to-end pipeline: Research → Content → VLM Automation → Social Posting | Webhook | ⭐⭐⭐⭐⭐ |
| **`llm-research-generator.json`** | LLM-focused research content generation with advanced formatting | Webhook | ⭐⭐⭐ |
| **`vlm-instagram-automation.json`** | VLM-powered Instagram posting with intelligent screen analysis | Webhook | ⭐⭐⭐⭐ |
| **`scheduled-content-pipeline.json`** | Automated scheduled content generation (Mon/Wed/Fri 9AM) | Cron Schedule | ⭐⭐⭐⭐ |

---

## 🚀 **Quick Start**

### **1. Import Workflows**
1. Open n8n (usually `http://localhost:5678`)
2. Go to **Workflows** → **Import from File**
3. Import all 4 JSON files from this directory
4. Activate each workflow

### **2. Configure Backend Services**
Ensure your backend services are running:
```bash
# Start the backend API server
cd backend/
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### **3. Test Individual Components**
```bash
# Test LLM Research Generator
curl -X POST http://localhost:5678/webhook/generate-research \
  -H "Content-Type: application/json" \
  -d '{
    "research_query": "latest AI trends in 2025",
    "research_type": "market",
    "max_length": 1000
  }'

# Test VLM Instagram Automation  
curl -X POST http://localhost:5678/webhook/instagram-auto \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Check out this amazing AI breakthrough! 🤖✨ #AI #Innovation #TechTrends"
  }'
```

---

## 🔧 **Detailed Workflow Architecture**

### **🎪 Main Research-to-Social Pipeline**
**File**: `main-research-to-social-workflow.json`

```mermaid
graph TD
    A[Research Request] --> B[LLM Generation]
    B --> C[Content Processor]
    C --> D{Platform Router}
    D -->|Instagram| E[VLM Screenshot]
    D -->|Twitter| F[Twitter Content]
    E --> G[Action Analyzer]
    G --> H[Execute Mobile Action]
    H --> I[Final Verification]
    F --> J[Twitter Response]
```

**Features:**
- ✅ Dynamic content formatting for Instagram/Twitter
- ✅ Intelligent VLM screen analysis and action planning
- ✅ Automated mobile device control
- ✅ Screenshot verification and image serving
- ✅ Error handling and retry logic
- ✅ Platform-specific content optimization

**Webhook Endpoint**: `POST /webhook/research-to-social`

**Sample Request**:
```json
{
  "research_query": "sustainable technology innovations 2025",
  "platform": "instagram",
  "context": "Generate engaging social media content",
  "max_length": 1200
}
```

**Sample Response**:
```json
{
  "success": true,
  "workflow_type": "research_to_social_complete",
  "original_query": "sustainable technology innovations 2025",
  "content_generated": "🌱 Sustainable Tech Innovations Leading 2025...",
  "platform": "instagram",
  "execution_summary": {
    "llm_generation": "completed",
    "vlm_automation": "completed", 
    "social_posting": "completed"
  },
  "final_verification": {...},
  "metadata": {
    "workflow_duration": "completed",
    "screenshots_taken": 3,
    "actions_performed": 4
  }
}
```

### **🧠 LLM Research Generator**
**File**: `llm-research-generator.json`

**Features:**
- ✅ Advanced query enhancement and context building
- ✅ Multiple research types (general, technical, academic, market)
- ✅ Content analysis and topic extraction
- ✅ Multiple output formats (markdown, plain text, structured)
- ✅ Reading time estimation and key point extraction

**Webhook Endpoint**: `POST /webhook/generate-research`

**Advanced Request Options**:
```json
{
  "research_query": "blockchain applications in healthcare",
  "research_type": "technical",
  "target_audience": "healthcare professionals",
  "content_format": "informative",
  "max_length": 1500,
  "tone": "professional",
  "include_sources": true
}
```

### **📱 VLM Instagram Automation**
**File**: `vlm-instagram-automation.json`

**Features:**
- ✅ Intelligent screen state recognition (home, camera, editing, caption)
- ✅ Dynamic workflow planning based on current Instagram screen
- ✅ Content validation and character limit checking
- ✅ Automated coordinate-based mobile actions
- ✅ Step-by-step execution with verification
- ✅ Session tracking and progress monitoring

**Workflow Steps**:
1. **Device Connection Check** → Verify mobile device is connected
2. **Initial Screenshot** → Capture current Instagram screen
3. **Workflow Planning** → Analyze screen and plan automation steps
4. **Step Execution** → Execute taps, swipes, text input
5. **Progress Monitoring** → Continue until posting is complete
6. **Final Verification** → Confirm successful post

**Webhook Endpoint**: `POST /webhook/instagram-auto`

### **⏰ Scheduled Content Pipeline**
**File**: `scheduled-content-pipeline.json`

**Schedule**: Every Monday, Wednesday, Friday at 9:00 AM

**Features:**
- ✅ Rotating content topics (AI, sustainability, remote work, etc.)
- ✅ Automatic failure detection and retry logic
- ✅ Comprehensive logging and reporting
- ✅ Smart retry strategies based on failure type
- ✅ Next run scheduling and planning

**Content Topics Rotation**:
1. Artificial Intelligence Trends
2. Sustainable Technology Innovations
3. Remote Work Productivity Tips
4. Digital Marketing Strategies
5. Cybersecurity Best Practices
6. Blockchain Applications
7. Machine Learning Insights
8. Startup Ecosystem Updates
9. Tech Industry Analysis
10. Future of Work Predictions

---

## 🛠 **Configuration & Setup**

### **Environment Variables**
Ensure these are set in your backend `.env` file:
```bash
# API Keys
ANTHROPIC_API_KEY=your_anthropic_key_here
HUGGINGFACE_API_KEY=your_huggingface_key_here

# Mobile Automation
ADB_PATH=adb
DEVICE_ID=
ACTION_DELAY=2.0

# VLM Configuration
VLM_PROVIDER=anthropic
VLM_MODEL=claude-3-haiku-20240307
```

### **Prerequisites**
- ✅ n8n installed and running (`npm install -g n8n`)
- ✅ Backend API server running on port 8000
- ✅ Android device connected with USB debugging enabled
- ✅ Valid API keys for Anthropic/Hugging Face
- ✅ ADB (Android Debug Bridge) installed

### **Mobile Device Setup**
1. Enable **Developer Options** on Android device
2. Enable **USB Debugging** in Developer Options
3. Connect device via USB and authorize computer
4. Verify connection: `adb devices`
5. Install Instagram app and ensure it's accessible

---

## 📊 **Monitoring & Analytics**

### **Workflow Execution Tracking**
Each workflow provides detailed execution logs:

```json
{
  "session_id": "ig_1737849600000_abc123",
  "execution_summary": {
    "total_steps": 11,
    "completed_steps": 11,
    "success_rate": "100%",
    "execution_time": "45s"
  },
  "performance_metrics": {
    "llm_response_time": "8s",
    "screenshot_analysis_time": "12s",
    "mobile_actions_time": "25s"
  }
}
```

### **Error Handling & Recovery**
- 🔄 **Automatic Retry**: API timeouts, temporary failures
- 📱 **Device Reconnection**: USB debugging issues
- 🖼️ **Screenshot Recovery**: VLM analysis failures
- ⏰ **Scheduled Recovery**: Failed scheduled runs retry after 30 minutes

---

## 🎯 **Usage Examples**

### **1. Generate Research Content**
```bash
curl -X POST http://localhost:5678/webhook/generate-research \
  -H "Content-Type: application/json" \
  -d '{
    "research_query": "quantum computing applications in finance",
    "research_type": "technical",
    "target_audience": "fintech professionals",
    "max_length": 800
  }'
```

### **2. Automate Instagram Post**
```bash
curl -X POST http://localhost:5678/webhook/instagram-auto \
  -H "Content-Type: application/json" \
  -d '{
    "content": "🚀 Exciting developments in quantum computing are revolutionizing finance! From risk analysis to fraud detection, quantum algorithms are opening new possibilities. #QuantumComputing #Fintech #Innovation",
    "workflow_type": "guided",
    "step_delay": 3
  }'
```

### **3. Complete Research-to-Social Pipeline**
```bash
curl -X POST http://localhost:5678/webhook/research-to-social \
  -H "Content-Type: application/json" \
  -d '{
    "research_query": "environmental impact of renewable energy adoption",
    "platform": "instagram",
    "max_length": 1000
  }'
```

---

## 🔍 **Troubleshooting**

### **Common Issues**

| Issue | Cause | Solution |
|-------|-------|----------|
| **Device not connected** | USB debugging disabled | Enable USB debugging, reconnect device |
| **API timeout** | Backend server down | Restart backend: `uvicorn app.main:app --reload` |
| **VLM analysis failed** | Invalid API key | Check ANTHROPIC_API_KEY in .env |
| **Screenshot failed** | ADB path incorrect | Verify ADB_PATH in .env points to valid adb |
| **Workflow import error** | n8n version mismatch | Update to n8n v1.0+ |

### **Debug Commands**
```bash
# Test device connection
adb devices

# Test backend API
curl http://localhost:8000/vlm/device-status

# Test n8n webhook
curl http://localhost:5678/webhook/test

# Check workflow execution logs in n8n dashboard
```

---

## 🎉 **Advanced Features**

### **Custom Coordinate Mapping**
Override default Instagram UI coordinates:
```json
{
  "content": "Your post content here",
  "custom_coordinates": {
    "post_button": {"x": 50, "y": 95},
    "gallery_button": {"x": 20, "y": 85},
    "caption_field": {"x": 50, "y": 40},
    "share_button": {"x": 85, "y": 10}
  }
}
```

### **Batch Content Generation**
Process multiple research queries:
```json
{
  "batch_queries": [
    "AI in healthcare 2025",
    "sustainable energy innovations",
    "remote work trends"
  ],
  "platform": "instagram",
  "schedule_posts": true,
  "delay_between_posts": 3600
}
```

### **Multi-Platform Publishing**
Automatically format content for multiple platforms:
```json
{
  "research_query": "blockchain in supply chain",
  "platforms": ["instagram", "twitter", "linkedin"],
  "optimize_for_engagement": true
}
```

---

## 📚 **Additional Resources**

- **[n8n Documentation](https://docs.n8n.io/)**
- **[Backend API Documentation](../backend/README.md)**
- **[VLM Setup Guide](../VLM_SETUP_GUIDE.md)**
- **[Mobile Automation Guide](../automation/README.md)**

---

## 🤝 **Contributing**

To extend or modify workflows:

1. **Export from n8n**: Workflows → Export → Download JSON
2. **Edit workflow files** in this directory
3. **Test locally** before committing
4. **Update this README** with new features

---

## 📄 **License**

This project is part of the Drizz Demo automation suite. See main project LICENSE for details.

---

**🎯 Ready to automate your research-to-social content pipeline? Import these workflows and let the AI do the heavy lifting!** 🚀
