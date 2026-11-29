# Start backend (FastAPI :8000) and frontend (Vite :5173) in two windows. Run scripts/db-start.ps1 first.
$root = Resolve-Path (Join-Path $PSScriptRoot '..')
. (Join-Path $PSScriptRoot 'env.ps1')
Start-Process powershell -ArgumentList '-NoExit', '-Command', "cd '$root\backend'; .\.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000 --reload"
Start-Process powershell -ArgumentList '-NoExit', '-Command', "cd '$root\frontend'; . '$root\scripts\env.ps1'; npm run dev"
Write-Output 'Backend http://localhost:8000/docs  ·  Frontend http://localhost:5173'
