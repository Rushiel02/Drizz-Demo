import React, { useState } from "react";
import { startAutomation } from "../api";

export default function AutomationPanel() {
  const [status, setStatus] = useState("");

  const handleStart = async () => {
    const res = await startAutomation();
    setStatus(res);
  };

  return (
    <div style={{ border: "1px solid #ccc", padding: "15px", borderRadius: "8px" }}>
      <h3>Automation</h3>
      <button onClick={handleStart} style={{ padding: "8px 12px" }}>Start Automation</button>
      {status && <p style={{ marginTop: "10px" }}>{status}</p>}
    </div>
  );
}
