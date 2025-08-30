# Environment Switcher Script
# Usage: .\switch_env.ps1 llm    (for LLM-focused testing)
# Usage: .\switch_env.ps1 vlm    (for VLM-focused testing)

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("llm", "vlm")]
    [string]$EnvType
)

$backendPath = $PSScriptRoot

if ($EnvType -eq "llm") {
    Write-Host "🧠 Switching to LLM-focused environment..." -ForegroundColor Cyan
    Copy-Item "$backendPath\.env.llm" "$backendPath\.env" -Force
    Write-Host "✅ Environment switched to LLM mode" -ForegroundColor Green
    Write-Host "📝 Focus: Research generation with Hugging Face + DSPy" -ForegroundColor Yellow
    Write-Host "🔧 VLM features: DISABLED" -ForegroundColor Red
} 
elseif ($EnvType -eq "vlm") {
    Write-Host "🔍 Switching to VLM-focused environment..." -ForegroundColor Cyan  
    Copy-Item "$backendPath\.env.vlm" "$backendPath\.env" -Force
    Write-Host "✅ Environment switched to VLM mode" -ForegroundColor Green
    Write-Host "📱 Focus: Mobile automation with Anthropic Claude Vision" -ForegroundColor Yellow
    Write-Host "🧠 LLM features: MINIMAL" -ForegroundColor Red
}

Write-Host ""
Write-Host "🚀 Next steps:" -ForegroundColor Magenta
Write-Host "1. Add your API keys to .env file"
Write-Host "2. Start backend: python -m uvicorn app.main:app --reload --port 8000"
Write-Host "3. Start frontend: npm start (in desktop-app folder)"  
Write-Host "4. Open http://localhost:3000 and click 'VLM Tester' button"
