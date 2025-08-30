import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';

export default function MinimalWorkflowRealtime() {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [workflowId, setWorkflowId] = useState(null);
  const [statusEntry, setStatusEntry] = useState(null);
  const pollingRef = useRef(null);

  const startWorkflow = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setStatusEntry(null);
    try {
      const res = await axios.post('/llm/instagram-workflow', { research_query: query, platform: 'instagram' });
      if (res.data && res.data.workflow_id) {
        setWorkflowId(res.data.workflow_id);
        pollStatus(res.data.workflow_id);
      } else {
        setStatusEntry({ status: 'failed', error: 'No workflow_id returned' });
        setLoading(false);
      }
    } catch (err) {
      setStatusEntry({ status: 'failed', error: err.message || 'Failed to start workflow' });
      setLoading(false);
    }
  };

  const pollStatus = (id) => {
    // clear existing poller
    if (pollingRef.current) clearInterval(pollingRef.current);

    pollingRef.current = setInterval(async () => {
      try {
        const res = await axios.get(`/llm/workflow/status/${id}`);
        setStatusEntry(res.data);
        if (res.data.status === 'completed' || res.data.status === 'failed') {
          clearInterval(pollingRef.current);
          setLoading(false);
        }
      } catch (err) {
        clearInterval(pollingRef.current);
        setStatusEntry({ status: 'failed', error: 'Error polling workflow status' });
        setLoading(false);
      }
    }, 2000);
  };

  useEffect(() => {
    return () => {
      if (pollingRef.current) clearInterval(pollingRef.current);
    };
  }, []);

  return (
    <div className="p-4">
      <h1 className="text-2xl font-bold mb-4">Instagram Automation (Realtime)</h1>
      <div className="mb-4">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter research query..."
          className="border p-2 w-full"
        />
      </div>
      <button onClick={startWorkflow} disabled={loading} className="bg-blue-600 text-white px-4 py-2 rounded">
        {loading ? 'Starting...' : 'Start Workflow'}
      </button>

      {statusEntry && (
        <div className="mt-6 p-4 border rounded">
          <h2 className="text-lg font-semibold">Workflow Status: {statusEntry.status}</h2>
          <p>Started: {statusEntry.started_at ? new Date(statusEntry.started_at*1000).toLocaleTimeString() : '—'}</p>
          <div className="mt-3">
            <h3 className="font-medium">Steps</h3>
            <ul className="list-disc ml-6">
              {statusEntry.steps && statusEntry.steps.map((s, idx) => (
                <li key={idx}>
                  <strong>{s.step}:</strong> {s.status} {s.message ? `— ${s.message}` : ''}
                </li>
              ))}
            </ul>
          </div>

          {statusEntry.llm_content && (
            <div className="mt-3">
              <h3 className="font-medium">Generated Content</h3>
              <pre className="whitespace-pre-wrap bg-gray-50 p-3 rounded">{statusEntry.llm_content}</pre>
            </div>
          )}

          {statusEntry.workflow_result && (
            <div className="mt-3">
              <h3 className="font-medium">Automation Result</h3>
              <pre className="whitespace-pre-wrap bg-gray-50 p-3 rounded">{JSON.stringify(statusEntry.workflow_result, null, 2)}</pre>
            </div>
          )}

          {statusEntry.error && (
            <div className="mt-3 text-red-600">
              <strong>Error:</strong> {statusEntry.error}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
