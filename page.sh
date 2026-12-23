#!/usr/bin/env bash
set -euo pipefail

action=$1
app=$2
if [[ $app == *.py ]]; then
    file=${app##*/}
    name=${3:-${file%.py}}
elif [[ $app =~ ^[a-z]([a-z0-9-]{0,61}[a-z0-9])?$ ]]; then
    name=${3:-$app}
    app=$app/app.py
else
    echo "Pass a notebook.py path or a page folder." >&2
    exit 1
fi
if [[ $action == edit ]]; then
    mkdir -p -- "$(dirname -- "$app")"
    exec uv run --locked marimo edit --headless -- "$app"
fi
if [[ ! $name =~ ^[a-z]([a-z0-9-]{0,61}[a-z0-9])?$ ]]; then
    echo "Pass a page name after the path, e.g. mnist-study." >&2
    exit 1
fi

tmp=$(mktemp -d)
trap 'rm -r "$tmp"' EXIT
mkdir "$tmp/$name"
page=$tmp/$name/index.html
uv run --locked marimo export html-wasm --single-file --mode run --no-show-code --no-execute -o "$page" -- "$app"
if [[ $action == preview ]]; then
    echo "http://127.0.0.1:8080/$name/"
    python -m http.server 8080 --bind 127.0.0.1 --directory "$tmp"
    exit
fi
[[ $action == deploy ]] || exit 1

if [[ -z ${KUBECONFIG:-} ]]; then
    talos=$HOME/Projects/infra/talos
    if [[ ! -f $talos/topf.yaml ]]; then
        echo "Clone infra to ~/Projects/infra or set KUBECONFIG." >&2
        exit 1
    fi
    config=$tmp/.kubeconfig
    (
        umask 077
        cd "$talos"
        nix develop .. -c topf kubeconfig --validity 5m > "$config"
    )
    if [[ ! -s $config ]]; then
        echo "topf returned an empty kubeconfig." >&2
        exit 1
    fi
    export KUBECONFIG=$config
fi

digest=$(sha256sum < "$page")
# Verify the upload outside the web root before replacing the live page.
# shellcheck disable=SC2016 # The pod expands these variables.
kubectl -n marimo exec -i deployment/marimo -c marimo -- sh -eu -c '
    upload=$(mktemp /data/upload.XXXXXXXX)
    trap "rm -f $upload" EXIT
    cat > "$upload"
    echo "$2  $upload" | sha256sum -c -
    mkdir -p "/data/public/$1"
    mv "$upload" "/data/public/$1/index.html"
' sh "$name" "${digest%% *}" < "$page"
echo "https://marimo.0xbf.ch/$name/"
