# First-time database setup on a new machine (README, Cai dat buoc 4). Run once, from any folder:
#   powershell -ExecutionPolicy Bypass -File scripts/setup-db.ps1
# Needs the PostgreSQL 18 binaries in <DevTools>\pgsql (DevTools = $env:PMS_DEVTOOLS, default D:\DevTools).
# Makes the same cluster as the BA lead's machine: UTF8, ICU vi-VN, time zone Asia/Ho_Chi_Minh,
# user pms_app (password from backend/.env) and the 3 databases pms_proto / pms_review / pms_test.
param(
    [string]$DataDir = "",
    [int]$Port = 5432
)
$ErrorActionPreference = "Stop"
$dt = if ($env:PMS_DEVTOOLS) { $env:PMS_DEVTOOLS } else { "D:\DevTools" }
if (-not $DataDir) { $DataDir = "$dt\pgdata" }
$log = if ($DataDir -eq "$dt\pgdata") { "$dt\pglog\postgres.log" } else { "$dt\pglog\$(Split-Path $DataDir -Leaf).log" }
$bin = "$dt\pgsql\bin"
if (-not (Test-Path "$bin\initdb.exe")) { throw "PostgreSQL 18 not found in $bin (README, Cai dat buoc 1)" }

# password of pms_app = the one in backend/.env, so the app and the tests connect without changes
$envFile = Join-Path $PSScriptRoot "..\backend\.env"
$line = Get-Content $envFile | Where-Object { $_ -like "DATABASE_URL=*" } | Select-Object -First 1
$appPw = ([uri]($line -replace "^DATABASE_URL=postgresql\+psycopg", "postgresql")).UserInfo.Split(":")[1]
if (-not $appPw) { throw "No password in DATABASE_URL of $envFile" }

New-Item -ItemType Directory -Force "$dt\secrets", "$dt\pglog" | Out-Null
$suFile = "$dt\secrets\pg_superuser.pw"
if (-not (Test-Path $suFile)) { [guid]::NewGuid().ToString("N") | Out-File -Encoding ascii -NoNewline $suFile }
$suPw = (Get-Content $suFile -Raw).Trim()

if (Test-Path "$DataDir\PG_VERSION") {
    Write-Output "Cluster already exists in $DataDir (skip initdb)"
} else {
    & "$bin\initdb.exe" -D $DataDir -U postgres --pwfile=$suFile -A scram-sha-256 -E UTF8 `
        --locale-provider=icu --icu-locale=vi-VN --locale=C `
        -c timezone=Asia/Ho_Chi_Minh -c log_timezone=Asia/Ho_Chi_Minh -c port=$Port
    if ($LASTEXITCODE -ne 0) { throw "initdb failed" }
}

& "$bin\pg_ctl.exe" -D $DataDir status | Out-Null
if ($LASTEXITCODE -ne 0) {
    & "$bin\pg_ctl.exe" -D $DataDir -l $log -w start
    if ($LASTEXITCODE -ne 0) { throw "PostgreSQL did not start (see $log)" }
}

$env:PGPASSWORD = $suPw
function Invoke-Sql([string]$sql) {
    $out = & "$bin\psql.exe" -h localhost -p $Port -U postgres -d postgres -v ON_ERROR_STOP=1 -Atc $sql
    if ($LASTEXITCODE -ne 0) { throw "psql failed: $sql" }
    return $out
}
if (-not (Invoke-Sql "select 1 from pg_roles where rolname = 'pms_app'")) {
    Invoke-Sql "create role pms_app login password '$appPw'" | Out-Null
}
foreach ($db in "pms_proto", "pms_review", "pms_test") {
    if (-not (Invoke-Sql "select 1 from pg_database where datname = '$db'")) {
        Invoke-Sql "create database $db owner pms_app" | Out-Null
    }
}
Remove-Item Env:PGPASSWORD
$appPw | Out-File -Encoding ascii -NoNewline "$dt\secrets\pg_app.pw"
Write-Output "OK: user pms_app and databases pms_proto, pms_review, pms_test on localhost:$Port"
Write-Output "Next: python scripts/doctor.py, then scripts/reset-demo.ps1 (fills the demo data)"
