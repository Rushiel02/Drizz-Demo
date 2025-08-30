import React, { useState } from "react";
import { askLLM } from "../api";

export default function LLMForm() {
  const [query, setQuery] = useState("");
  const [response, setResponse] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    const res = await askLLM(query);
    setResponse(res);
  };

  return (
    <div style={{ border: "1px solid #ccc", padding: "15px", borderRadius: "8px" }}>
      <h3>Ask LLM</h3>
      <form onSubmit={handleSubmit}>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter topic..."
          style={{ width: "100%", padding: "8px" }}
        />
        <button type="submit" style={{ marginTop: "10px", padding: "8px 12px" }}>Ask</button>
      </form>
      {response && (
        <div style={{ marginTop: "15px", background: "#f4f4f4", padding: "10px", borderRadius: "6px" }}>
          <strong>Response:</strong>
          <p>{response}</p>
        </div>
      )}
    </div>
  );
}
