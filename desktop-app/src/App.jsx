import React from 'react';
import { useState } from 'react';
import MinimalWorkflow from './MinimalWorkflow';
import VLMTester from './VLMTester';

function App() {
  const [currentView, setCurrentView] = useState('workflow'); // 'workflow' or 'vlm'

  // Show VLM tester if selected
  if (currentView === 'vlm') {
    return <VLMTester onBack={() => setCurrentView('workflow')} />;
  }

  // Show minimal workflow interface with option to access VLM tester
  return (
    <div className="relative">
      {/* VLM Tester Access Button */}
      <button
        onClick={() => setCurrentView('vlm')}
        className="fixed top-4 right-4 z-50 bg-gray-800 hover:bg-gray-700 text-white text-sm font-medium py-2 px-4 rounded-full transition-colors shadow-lg"
      >
        🔍 VLM Tester
      </button>
      
      <MinimalWorkflow />
    </div>
  );
}

export default App;
