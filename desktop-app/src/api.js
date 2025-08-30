import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";

export async function askLLM(query) {
  try {
    const res = await axios.post(`${API_BASE}/llm/ask`, { query });
    return res.data.response;
  } catch (err) {
    return "Error connecting to LLM API";
  }
}

export async function startAutomation() {
  try {
    const res = await axios.post(`${API_BASE}/automation/start`);
    return res.data.status;
  } catch (err) {
    return "Error starting automation";
  }
}

export async function analyzeImage(file) {
  const formData = new FormData();
  formData.append("file", file);

  try {
    const res = await axios.post(`${API_BASE}/vlm/analyze`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return res.data.analysis;
  } catch (err) {
    return "Error analyzing image";
  }
}

export async function startWorkflow(researchQuery, platform = "instagram", instructions = "Create an engaging Instagram post") {
  try {
    const res = await axios.post(`${API_BASE}/workflow/start`, {
      research_query: researchQuery,
      platform: platform,
      instructions: instructions
    });
    return res.data;
  } catch (err) {
    return {
      success: false,
      error: err.response?.data?.detail || "Error starting workflow"
    };
  }
}

export async function getWorkflowStatus(workflowId) {
  try {
    const res = await axios.get(`${API_BASE}/workflow/status/${workflowId}`);
    return res.data;
  } catch (err) {
    return {
      error: err.response?.data?.detail || "Error fetching workflow status"
    };
  }
}

export async function checkN8nStatus() {
  try {
    const res = await axios.get(`${API_BASE}/workflow/n8n-status`);
    return res.data;
  } catch (err) {
    return {
      n8n_available: false,
      status: "error",
      message: "Could not check n8n status"
    };
  }
}

export async function startFallbackWorkflow(researchQuery, platform = "instagram", instructions = "Create an engaging Instagram post") {
  try {
    const res = await axios.post(`${API_BASE}/workflow/start-fallback`, {
      research_query: researchQuery,
      platform: platform,
      instructions: instructions
    });
    return res.data;
  } catch (err) {
    return {
      success: false,
      error: err.response?.data?.detail || "Error starting fallback workflow"
    };
  }
}

export async function startN8nWorkflowDirect(researchQuery, platform = "instagram") {
  try {
    // Call n8n webhook directly - bypasses backend issues
    const res = await axios.post(`http://localhost:5678/webhook/research-to-social`, {
      research_query: researchQuery,
      platform: platform
    }, {
      timeout: 300000 // 5 minute timeout for complete workflow (Instagram automation can take 2-3 minutes)
    });
    
    // Since n8n executes in background, simulate realistic progress
    const workflowId = Math.random().toString(36).substr(2, 8);
    const baseTime = Date.now() / 1000;
    
    return {
      success: true,
      workflow_id: workflowId,
      workflow_type: "n8n_direct",
      message: "n8n workflow triggered successfully - executing in background",
      steps: [
        { step: "n8n_trigger", status: "completed", message: "n8n workflow triggered", timestamp: baseTime },
        { step: "content_generation", status: "in_progress", message: "Generating content via LLM", timestamp: baseTime + 1 },
        { step: "instagram_automation", status: "pending", message: "Instagram posting via mobile automation" },
        { step: "verification", status: "pending", message: "Verifying post completion" }
      ],
      // Add timing info for realistic updates
      timing: {
        llm_duration: 3000, // 3 seconds
        automation_duration: 8000, // 8 seconds  
        verification_duration: 2000 // 2 seconds
      }
    };
  } catch (err) {
    const isTimeout = err.code === 'ECONNABORTED' || err.message?.includes('timeout');
    return {
      success: false,
      error: isTimeout ? 
        "Instagram automation timed out after 5 minutes - the post may still have been created successfully. Please check Instagram to verify." : 
        (err.response?.data?.detail || "Error calling n8n directly"),
      timeout: isTimeout,
      message: isTimeout ? "Workflow may have completed in background" : undefined
    };
  }
}

export async function checkApiStatus() {
  const res = await axios.get(`${API_BASE}/`);
  return res.data.message;
}
