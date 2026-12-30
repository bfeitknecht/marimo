# The commands for this repository.

# kubectl uses the cluster kubeconfig in the infra repo root, next to this repo.
export KUBECONFIG := justfile_directory() / ".." / "infra" / "kubeconfig"

# List the commands
default:
    @just --list

# Serve the WASM export of a notebook with live reload on http://127.0.0.1:8080. --edit: open the editor.
[arg("edit", long, value="yes")]
[arg("port", long)]
serve notebook slug="" port="8080" edit="":
    bash scripts/page.sh {{ if edit == "" { "serve" } else { "edit" } }} {{ quote(notebook) }} {{ quote(slug) }} {{ quote(port) }}

# Edit a notebook on a Google Colab GPU. It costs compute units. --gpu none, T4, L4, G4, A100 or H100
[arg("gpu", long)]
[arg("port", long)]
colab notebook gpu="T4" port="2718":
    bash scripts/colab.sh {{ quote(notebook) }} {{ quote(gpu) }} {{ quote(port) }}

# Create a notebook in the editor
new notebook: (serve notebook "" "" "yes")

# Format every file (treefmt.toml). --check only reports.
[arg("check", long, value="--ci")]
fmt check="":
    treefmt {{ check }}

# Run each notebook
test:
    for path in notebooks/*.py; do uv run --locked python "$path" || exit 1; done

# Everything CI runs: format, lint, tests
check: (fmt "--ci") _lint test

# Remove build output
clean:
    rm -rf dist

# Put one page online. It needs no version or Git tag.
[group("on request")]
publish notebook slug="":
    bash scripts/page.sh publish {{ quote(notebook) }} {{ quote(slug) }}

# Manage the live pages: logs
[group("on request")]
[positional-arguments]
admin *command:
    #!/usr/bin/env bash
    set -euo pipefail
    case "${1:-}" in
        logs) exec kubectl -n marimo logs deploy/marimo -f ;;
        *) echo "admin: logs" ;;
    esac

# Lint the scripts and the notebooks
_lint:
    shellcheck scripts/*.sh
    ruff check notebooks
    uv run --locked marimo check --strict notebooks/*.py
