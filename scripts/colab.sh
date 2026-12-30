#!/usr/bin/env bash
# Edit a notebook on a Google Colab machine. The editor opens in the local browser.
# Changes come back to the local file. The machine stops at the end.
set -euo pipefail

file="$1" gpu="$2" port="$3" name=marimo
[[ -f "$file" ]] || file="notebooks/$1.py"
[[ -f "$file" ]] || { echo "colab: no notebook '$1'" >&2; exit 1; }

cli() { uvx --quiet --from google-colab-cli==0.8.1 colab "$@"; }
if cli sessions | grep -qF "[$name]"; then
  echo "colab: '$name' runs already. Stop it: uvx --from google-colab-cli colab stop -s $name" >&2
  exit 1
fi

dir="$(mktemp -d)"
cat >"$dir/config" <<CONFIG
Host colab
  User root
  IdentityFile $dir/key
  IdentitiesOnly yes
  IdentityAgent none
  ProxyCommand uvx --quiet --from google-colab-cli==0.8.1 colab ssh --proxy-mode -s $name -i $dir/key
  StrictHostKeyChecking no
  UserKnownHostsFile /dev/null
  LogLevel ERROR
  ControlMaster auto
  ControlPath $dir/s
  ControlPersist yes
  ServerAliveInterval 30
CONFIG
remote() { ssh -F "$dir/config" colab "$@"; }

# Write the remote notebook to the local file, only if it is complete and different.
pull() {
  remote 'cat /content/notebook.py && echo "# colab-end"' >"$dir/new" 2>/dev/null || return 0
  [[ "$(tail -n 1 "$dir/new")" == "# colab-end" ]] || return 0
  sed '$d' "$dir/new" >"$dir/notebook.py"
  cmp -s "$dir/notebook.py" "$file" || cat "$dir/notebook.py" >"$file"
}

finish() {
  trap - EXIT INT TERM HUP
  [[ -z "${loop:-}" ]] || kill "$loop" 2>/dev/null || true
  [[ -z "${ready:-}" ]] || pull
  ssh -F "$dir/config" -O exit colab 2>/dev/null || true
  cli stop -s "$name" || echo "colab: STOP FAILED. The machine still costs units: colab stop -s $name" >&2
  rm -rf "$dir"
}
trap finish EXIT
trap 'exit 130' INT TERM HUP

ssh-keygen -q -t ed25519 -N "" -f "$dir/key"
if [[ "$gpu" == none ]]; then cli new -s "$name"; else cli new -s "$name" --gpu "$gpu"; fi
remote 'cat > /content/notebook.py' <"$file"
ready=yes
remote 'python3 -m pip install -q "marimo>=0.26.1,<0.27" uv' 2>&1 | grep -v 'root user' || true
while sleep 15; do pull; done &
loop=$!
echo "colab: open the address below. Ctrl+C, then y, saves the notebook and stops the machine."
ssh -t -F "$dir/config" -L "127.0.0.1:$port:127.0.0.1:$port" colab \
  "cd /content && python3 -m marimo edit notebook.py --headless --host 127.0.0.1 --port $port" || true
