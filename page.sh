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

tmp=$(mktemp -d)
trap 'rm -r "$tmp"' EXIT
mkdir "$tmp/$name"
page=$tmp/$name/index.html
uv run --locked marimo export html-wasm "$app" --single-file --mode run --no-show-code -o "$page"
if [[ $action == preview ]]; then
    echo "http://127.0.0.1:8080/$name/"
    python -m http.server 8080 --bind 127.0.0.1 --directory "$tmp"
    exit
fi
[[ $action == deploy ]] || exit 1

digest=$(sha256sum < "$page")
# Verify the upload outside the web root before replacing the live page.
# shellcheck disable=SC2016 # The pod expands these variables.
kubectl -n marimo exec -i deployment/marimo -- sh -eu -c '
    upload=$(mktemp /data/upload.XXXXXXXX)
    trap "rm -f $upload" EXIT
    cat > "$upload"
    echo "$2  $upload" | sha256sum -c -
    mkdir -p "/data/public/$1"
    mv "$upload" "/data/public/$1/index.html"
' sh "$name" "${digest%% *}" < "$page"
echo "https://marimo.0xbf.ch/$name/"
