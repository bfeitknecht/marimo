export KUBECONFIG := justfile_directory() / ".." / "infra" / "kubeconfig"

default:
    @just --list

# List notebook slugs.
list:
    @for path in notebooks/*.py; do basename "$path" .py; done

# Create or edit a notebook.
edit notebook:
    bash scripts/page.sh edit {{ quote(notebook) }}

# Serve a browser preview of the WASM export.
preview notebook slug="":
    bash scripts/page.sh preview {{ quote(notebook) }} {{ quote(slug) }}

# Publish one page without a version or Git tag.
deploy notebook slug="":
    bash scripts/page.sh deploy {{ quote(notebook) }} {{ quote(slug) }}

# Check the project and run each notebook.
check:
    nixfmt --check flake.nix
    just --unstable --fmt --check
    shellcheck scripts/*.sh
    ruff format --check notebooks
    ruff check notebooks
    uv run --locked marimo check --strict notebooks/*.py
    for path in notebooks/*.py; do uv run --locked python "$path" || exit 1; done
