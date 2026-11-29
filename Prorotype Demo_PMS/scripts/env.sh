# source scripts/env.sh   (Git Bash)
# Runtimes live in D:/DevTools unless PMS_DEVTOOLS points elsewhere (README, Cai dat).
DT="${PMS_DEVTOOLS:-D:/DevTools}"
DT_POSIX="$(cygpath -u "$DT" 2>/dev/null || echo "$DT")"
export PATH="$DT_POSIX/node:$DT_POSIX/pgsql/bin:$PATH"
export npm_config_cache="$DT/cache/npm"
export PIP_CACHE_DIR="$DT/cache/pip"
export PGHOST=localhost
export PGPORT=5432
