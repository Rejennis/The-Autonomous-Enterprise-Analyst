Set-Location "$PSScriptRoot\.."
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
if (Test-Path .\.venv\Scripts\Activate.ps1) { .\.venv\Scripts\Activate.ps1 }
python -m uvicorn aea.api.app:app --reload --port 8000
