import React, { useState } from "react";
import { analyzeImage } from "../api";

export default function VLMPanel() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState("");

  const handleUpload = async () => {
    if (!file) return;
    const res = await analyzeImage(file);
    setResult(res);
  };

  return (
    <div style={{ border: "1px solid #ccc", padding: "15px", borderRadius: "8px" }}>
      <h3>VLM Analyzer</h3>
      <input type="file" onChange={(e) => setFile(e.target.files[0])} />
      <button onClick={handleUpload} style={{ marginTop: "10px", padding: "8px 12px" }}>Analyze</button>
      {result && <p style={{ marginTop: "10px" }}>{result}</p>}
    </div>
  );
}
