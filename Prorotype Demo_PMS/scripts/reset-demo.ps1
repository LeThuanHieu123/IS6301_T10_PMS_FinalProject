# Reset the demo database (pms_proto): rebuild schema with Alembic, seed from spec/raw, clock to 01/01/2026.
$backend = Join-Path $PSScriptRoot '..\backend'
& (Join-Path $backend '.venv\Scripts\python.exe') -c "import sys; sys.path.insert(0, r'$backend'); from app.data.seed.reset import reset_demo; print(reset_demo())"
