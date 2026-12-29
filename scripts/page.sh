#!/usr/bin/env bash
set -euo pipefail

action=$1
app=$2
slug_pattern='^[a-z]([a-z0-9-]{0,61}[a-z0-9])?$'
if [[ $app == *.py ]]; then
    if [[ $app != */* && ! -e $app ]]; then
        app=notebooks/$app
    fi
    file=${app##*/}
    name=${3:-${file%.py}}
elif [[ $app =~ $slug_pattern ]]; then
    name=${3:-$app}
    app=notebooks/$app.py
else
    echo "Pass a slug or a path to a Python notebook." >&2
    exit 1
fi
if [[ $action == edit ]]; then
    mkdir -p -- "$(dirname -- "$app")"
    exec uv run --locked marimo edit --headless -- "$app"
fi
if [[ ! -f $app ]]; then
    echo "Notebook not found: $app" >&2
    exit 1
fi
if [[ ! $name =~ $slug_pattern ]]; then
    echo "Pass a page name after the path, e.g. mnist-study." >&2
    exit 1
fi

renew_hint() {
    echo "$1" >&2
    echo 'Renew from the marimo repo in Nushell:' >&2
    echo "  nu -c 'cd ../infra/talos; umask rwx------ | ignore; let cfg = (nix develop .. -c topf kubeconfig); \$cfg | save -f ../kubeconfig'" >&2
    exit 1
}

if [[ $action == publish ]]; then
    if [[ ! -s ${KUBECONFIG:-} || ! -r ${KUBECONFIG:-} ]]; then
        renew_hint "Missing, empty or unreadable kubeconfig: ${KUBECONFIG:-../infra/kubeconfig}"
    fi
    if ! kubectl --kubeconfig="$KUBECONFIG" --request-timeout=10s auth whoami >/dev/null; then
        renew_hint "Cluster login failed. Check Tailscale. The certificate may have expired."
    fi
    if ! kubectl -n marimo --request-timeout=10s auth can-i create pods/exec --quiet; then
        echo "Deployment requires pods/exec access in the marimo namespace." >&2
        exit 1
    fi
fi

export_page() {
    uv run --locked marimo export html-wasm --single-file --mode run --no-show-code --no-execute --force -o "$1" -- "$app"
}

tmp=$(mktemp -d)
trap 'rm -r "$tmp"' EXIT
mkdir "$tmp/$name"
page=$tmp/$name/index.html
if [[ $action == serve ]]; then
    port=${4:-8080}
    preview() {
        touch "$tmp/stamp"
        export_page "$tmp/new.html" || return
        # The page asks each second if its file changed.
        cat >>"$tmp/new.html" <<'HTML'
<script>(()=>{let v;setInterval(async()=>{try{const n=(await fetch("",{method:"HEAD",cache:"no-store"})).headers.get("last-modified");if(v&&n&&n!==v)location.reload();v=n||v}catch{}},1000)})()</script>
HTML
        mv "$tmp/new.html" "$page"
    }
    preview
    while sleep 1; do
        if [[ $app -nt $tmp/stamp ]]; then preview || true; fi
    done &
    watcher=$!
    trap 'kill "$watcher"; rm -r "$tmp"' EXIT
    echo "http://127.0.0.1:$port/$name/"
    static-web-server --host 127.0.0.1 --port "$port" --root "$tmp"
    exit
fi
[[ $action == publish ]] || exit 1
export_page "$page"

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
