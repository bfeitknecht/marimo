#!/usr/bin/env bash
set -euo pipefail

action=$1
name=$2
if [[ ! $name =~ ^[a-z]([a-z0-9-]{0,61}[a-z0-9])?$ ]]; then
    echo "Use a DNS label that starts with a lowercase letter." >&2
    exit 1
fi
app=$name/app.py
if [[ $action == edit ]]; then
    mkdir -p "$name"
    exec uv run --locked marimo edit --headless "$app"
fi

if [[ $action == deploy ]]; then
    services=$(kn service list -n whimsy -o json)
    owner=$(jq -r --arg name "$name" '
        .items[] | select(.metadata.name == $name) |
        .metadata.labels["app.kubernetes.io/managed-by"] // "unknown"
    ' <<< "$services")
    if [[ -n $owner && $owner != marimo-pages ]]; then
        echo "Another app owns $name.0xbf.ch." >&2
        exit 1
    fi
fi

tmp=$(mktemp -d)
trap 'rm -r "$tmp"' EXIT
uv run --locked marimo export html-wasm "$app" --mode run --no-show-code -o "$tmp/site"
if [[ $action == preview ]]; then
    python -m http.server 8080 --bind 127.0.0.1 --directory "$tmp/site"
    exit
fi
[[ $action == deploy ]] || exit 1

engine=podman
if [[ $(uname) == Darwin ]]; then engine=docker; fi
repo=ghcr.io/bfeitknecht/marimo-$name
image=$repo:$(date -u +%Y%m%d%H%M%S)-$$
"$engine" build --platform linux/amd64 -f Dockerfile -t "$image" "$tmp/site"
"$engine" push "$image"
if [[ -z $owner ]]; then
    kn service create "$name" -n whimsy --image "$image" --port 8080 \
        --label app.kubernetes.io/managed-by=marimo-pages
else
    kn service update "$name" -n whimsy --image "$image"
fi
echo "https://$name.0xbf.ch"
