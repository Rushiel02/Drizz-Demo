import React, { useState, useRef } from 'react';
import axios from 'axios';

const API_BASE = "http://127.0.0.1:8000";

function VLMTester({ onBack }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [deviceStatus, setDeviceStatus] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [screenshotResult, setScreenshotResult] = useState(null);
  const [ocrResult, setOcrResult] = useState(null);
  const fileInputRef = useRef(null);

  // Check VLM service status
  const checkVLMStatus = async () => {
    try {
      const response = await axios.get(`${API_BASE}/vlm/status`);
      setDeviceStatus(response.data);
    } catch (error) {
      setDeviceStatus({ error: error.message });
    }
  };

  // Check device status  
  const checkDeviceStatus = async () => {
    try {
      const response = await axios.get(`${API_BASE}/vlm/device-status`);
      setDeviceStatus(response.data);
    } catch (error) {
      setDeviceStatus({ error: error.message });
    }
  };

  // Upload and analyze image
  const analyzeUploadedImage = async () => {
    if (!selectedFile) return;
    
    setIsAnalyzing(true);
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('task', 'Instagram UI analysis for automation');

    try {
      const response = await axios.post(`${API_BASE}/vlm/analyze-image`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setAnalysisResult(response.data);
    } catch (error) {
      setAnalysisResult({ error: error.message });
    }
    setIsAnalyzing(false);
  };

  // Take device screenshot and analyze
  const takeScreenshotAndAnalyze = async () => {
    setIsAnalyzing(true);
    try {
      const response = await axios.post(`${API_BASE}/vlm/screenshot`, {
        task_description: "Instagram posting workflow analysis"
      });
      setScreenshotResult(response.data);
      setAnalysisResult(response.data.analysis);
    } catch (error) {
      setScreenshotResult({ error: error.message });
    }
    setIsAnalyzing(false);
  };

  // Extract OCR text from screenshot
  const extractOCRText = async () => {
    try {
      const response = await axios.get(`${API_BASE}/vlm/ocr-text`);
      setOcrResult(response.data);
    } catch (error) {
      setOcrResult({ error: error.message });
    }
  };

  // Execute mobile action (tap)
  const executeMobileAction = async (action) => {
    try {
      const response = await axios.post(`${API_BASE}/vlm/mobile-action`, action);
      alert(`Action executed: ${JSON.stringify(response.data, null, 2)}`);
    } catch (error) {
      alert(`Action failed: ${error.message}`);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-6xl mx-auto">
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-3xl font-bold text-gray-900">🔍 VLM Testing Interface</h1>
          {onBack && (
            <button
              onClick={onBack}
              className="bg-gray-600 hover:bg-gray-700 text-white font-semibold py-2 px-4 rounded-lg transition-colors"
            >
              ← Back to Main
            </button>
          )}
        </div>
        
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          
          {/* Left Column - Controls */}
          <div className="space-y-6">
            
            {/* Status Check */}
            <div className="bg-white rounded-xl shadow-sm p-6 border">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">📊 Service Status</h2>
              <div className="space-y-3">
                <button
                  onClick={checkVLMStatus}
                  className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-lg transition-colors"
                >
                  Check VLM Service Status
                </button>
                <button
                  onClick={checkDeviceStatus}
                  className="w-full bg-green-600 hover:bg-green-700 text-white font-semibold py-2 px-4 rounded-lg transition-colors"
                >
                  Check Device Connection
                </button>
              </div>
              
              {deviceStatus && (
                <div className="mt-4 p-4 bg-gray-50 rounded-lg">
                  <pre className="text-sm text-gray-700 whitespace-pre-wrap">
                    {JSON.stringify(deviceStatus, null, 2)}
                  </pre>
                </div>
              )}
            </div>

            {/* Image Upload Analysis */}
            <div className="bg-white rounded-xl shadow-sm p-6 border">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">📷 Image Upload Analysis</h2>
              <div className="space-y-4">
                <input
                  type="file"
                  ref={fileInputRef}
                  onChange={(e) => setSelectedFile(e.target.files[0])}
                  accept="image/*"
                  className="w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
                />
                
                {selectedFile && (
                  <div className="p-3 bg-gray-50 rounded-lg">
                    <p className="text-sm text-gray-700">
                      Selected: {selectedFile.name} ({(selectedFile.size / 1024 / 1024).toFixed(2)} MB)
                    </p>
                  </div>
                )}
                
                <button
                  onClick={analyzeUploadedImage}
                  disabled={!selectedFile || isAnalyzing}
                  className="w-full bg-purple-600 hover:bg-purple-700 disabled:bg-gray-300 text-white font-semibold py-2 px-4 rounded-lg transition-colors flex items-center justify-center space-x-2"
                >
                  {isAnalyzing ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>
                      <span>Analyzing...</span>
                    </>
                  ) : (
                    <span>Analyze Uploaded Image</span>
                  )}
                </button>
              </div>
            </div>

            {/* Device Screenshot Analysis */}
            <div className="bg-white rounded-xl shadow-sm p-6 border">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">📱 Device Screenshot</h2>
              <div className="space-y-3">
                <button
                  onClick={takeScreenshotAndAnalyze}
                  disabled={isAnalyzing}
                  className="w-full bg-orange-600 hover:bg-orange-700 disabled:bg-gray-300 text-white font-semibold py-2 px-4 rounded-lg transition-colors"
                >
                  Take Screenshot & Analyze
                </button>
                
                <button
                  onClick={extractOCRText}
                  className="w-full bg-teal-600 hover:bg-teal-700 text-white font-semibold py-2 px-4 rounded-lg transition-colors"
                >
                  Extract Text (OCR)
                </button>
              </div>
            </div>

            {/* Mobile Actions */}
            <div className="bg-white rounded-xl shadow-sm p-6 border">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">📲 Mobile Actions</h2>
              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() => executeMobileAction({ action_type: "launch_instagram" })}
                  className="bg-pink-600 hover:bg-pink-700 text-white text-sm font-semibold py-2 px-3 rounded-lg transition-colors"
                >
                  Launch Instagram
                </button>
                <button
                  onClick={() => executeMobileAction({ action_type: "tap", x: 50, y: 50 })}
                  className="bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold py-2 px-3 rounded-lg transition-colors"
                >
                  Test Tap (50,50)
                </button>
                <button
                  onClick={() => executeMobileAction({ action_type: "text", text: "Hello from VLM!" })}
                  className="bg-gray-600 hover:bg-gray-700 text-white text-sm font-semibold py-2 px-3 rounded-lg transition-colors"
                >
                  Enter Text
                </button>
                <button
                  onClick={() => executeMobileAction({ 
                    action_type: "swipe", 
                    x: 50, y: 80, 
                    end_x: 50, end_y: 20 
                  })}
                  className="bg-yellow-600 hover:bg-yellow-700 text-white text-sm font-semibold py-2 px-3 rounded-lg transition-colors"
                >
                  Swipe Up
                </button>
              </div>
            </div>
          </div>

          {/* Right Column - Results */}
          <div className="space-y-6">
            
            {/* Analysis Results */}
            <div className="bg-white rounded-xl shadow-sm p-6 border">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">🧠 VLM Analysis Results</h2>
              <div className="bg-gray-50 rounded-lg p-4 min-h-[300px] max-h-[400px] overflow-y-auto">
                {analysisResult ? (
                  <div className="space-y-4">
                    {analysisResult.analysis && (
                      <div>
                        <h3 className="font-semibold text-gray-800 mb-2">Analysis:</h3>
                        <pre className="text-sm text-gray-700 whitespace-pre-wrap">
                          {typeof analysisResult.analysis === 'string' ? 
                            analysisResult.analysis : 
                            JSON.stringify(analysisResult.analysis, null, 2)
                          }
                        </pre>
                      </div>
                    )}
                    
                    {analysisResult.vlm_analysis && (
                      <div>
                        <h3 className="font-semibold text-gray-800 mb-2">VLM Details:</h3>
                        <pre className="text-sm text-gray-600 whitespace-pre-wrap">
                          {JSON.stringify(analysisResult.vlm_analysis, null, 2)}
                        </pre>
                      </div>
                    )}
                  </div>
                ) : (
                  <p className="text-gray-400 italic">VLM analysis results will appear here...</p>
                )}
              </div>
            </div>

            {/* OCR Results */}
            {ocrResult && (
              <div className="bg-white rounded-xl shadow-sm p-6 border">
                <h2 className="text-xl font-semibold text-gray-900 mb-4">📝 OCR Text Extraction</h2>
                <div className="bg-gray-50 rounded-lg p-4 max-h-[200px] overflow-y-auto">
                  <pre className="text-sm text-gray-700 whitespace-pre-wrap">
                    {JSON.stringify(ocrResult, null, 2)}
                  </pre>
                </div>
              </div>
            )}

            {/* Screenshot Info */}
            {screenshotResult && (
              <div className="bg-white rounded-xl shadow-sm p-6 border">
                <h2 className="text-xl font-semibold text-gray-900 mb-4">📸 Screenshot Info</h2>
                <div className="bg-gray-50 rounded-lg p-4">
                  <pre className="text-sm text-gray-700 whitespace-pre-wrap">
                    {JSON.stringify(screenshotResult.screenshot, null, 2)}
                  </pre>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default VLMTester;
