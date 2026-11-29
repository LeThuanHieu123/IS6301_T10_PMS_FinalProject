$dt = if ($env:PMS_DEVTOOLS) { $env:PMS_DEVTOOLS } else { "D:\DevTools" }
& "$dt\pgsql\bin\pg_ctl.exe" -D "$dt\pgdata" -m fast -w stop
