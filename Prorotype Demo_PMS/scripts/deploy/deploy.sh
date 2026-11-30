#!/usr/bin/env bash
set -euo pipefail

app_dir='Prorotype Demo_PMS'
checkout=${PMS_DEPLOY_CHECKOUT:?Set PMS_DEPLOY_CHECKOUT}
compose_env=${PMS_DEPLOY_ENV_FILE:?Set PMS_DEPLOY_ENV_FILE}
deployed_file=${STATE_DIRECTORY:?Run with pms-demo-deploy.service}/deployed-commit

cd "$checkout"
if [[ $(git branch --show-current) != main || -n $(git status --porcelain) ]]; then
    echo "Deploy requires a clean checkout of main at $checkout." >&2
    exit 1
fi

git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main
target=$(git rev-parse --verify refs/remotes/origin/main)
if ! git cat-file -e "$target:$app_dir/compose.yaml" 2>/dev/null; then
    echo 'Waiting for compose.yaml to be merged into origin/main.'
    exit 0
fi

if [[ -f $deployed_file && $(<"$deployed_file") == "$target" ]]; then
    exit 0
fi

if [[ ! -r $compose_env ]]; then
    echo "Compose environment file is missing or unreadable: $compose_env" >&2
    exit 1
fi

git merge --ff-only "$target"
if [[ $(git rev-parse HEAD) != "$target" ]]; then
    echo 'Local main is ahead of origin/main. Use a dedicated deploy checkout.' >&2
    exit 1
fi

cd "$app_dir"
compose=(docker compose --env-file "$compose_env")

echo "Deploying $target."
if ! "${compose[@]}" up -d --build --wait; then
    "${compose[@]}" ps -a || true
    "${compose[@]}" logs --no-color --tail=50 postgres prestart backend web || true
    exit 1
fi

if ! web_address=$("${compose[@]}" port web 8080) ||
    [[ ! $web_address =~ ^127\.0\.0\.1:[0-9]+$ ]]; then
    echo 'Compose did not publish the web service on 127.0.0.1.' >&2
    "${compose[@]}" ps -a || true
    exit 1
fi

if ! health=$(curl --noproxy '*' -fsS --max-time 5 "http://$web_address/api/health") ||
    [[ $health != '{"ok":true}' ]]; then
    echo "PMS health check failed at $web_address." >&2
    "${compose[@]}" logs --no-color --tail=50 backend web || true
    exit 1
fi

printf '%s\n' "$target" > "$deployed_file.next"
mv -fT "$deployed_file.next" "$deployed_file"
echo "Deployed $target. Health check passed."
