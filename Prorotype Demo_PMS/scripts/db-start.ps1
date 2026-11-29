$dt = if ($env:PMS_DEVTOOLS) { $env:PMS_DEVTOOLS } else { "D:\DevTools" }
$pg = "$dt\pgsql\bin\pg_ctl.exe"
& $pg -D "$dt\pgdata" status | Out-Null
if ($LASTEXITCODE -eq 0) { Write-Output "PostgreSQL is already running"; exit 0 }
New-Item -ItemType Directory -Force "$dt\pglog" | Out-Null
& $pg -D "$dt\pgdata" -l "$dt\pglog\postgres.log" -w start
