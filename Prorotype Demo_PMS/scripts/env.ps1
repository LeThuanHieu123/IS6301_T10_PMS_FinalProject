# Dot-source this file: . scripts/env.ps1
# Runtimes live in D:\DevTools unless PMS_DEVTOOLS points elsewhere (README, Cai dat).
$dt = if ($env:PMS_DEVTOOLS) { $env:PMS_DEVTOOLS } else { "D:\DevTools" }
$env:PATH = "$dt\node;$dt\pgsql\bin;" + $env:PATH
$env:npm_config_cache = "$dt\cache\npm"
$env:PIP_CACHE_DIR = "$dt\cache\pip"
$env:PGHOST = "localhost"
$env:PGPORT = "5432"
