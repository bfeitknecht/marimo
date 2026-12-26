export KUBECONFIG := justfile_directory() / ".." / "infra" / "kubeconfig"

default:
    @just --list

page := trim_start_match(invocation_directory(), justfile_directory() + "/")

edit notebook=page:
    bash page.sh edit {{ quote(notebook) }}

preview notebook=page slug="":
    bash page.sh preview {{ quote(notebook) }} {{ quote(slug) }}

# Publish one page without a version or Git tag.
deploy notebook=page slug="":
    bash page.sh deploy {{ quote(notebook) }} {{ quote(slug) }}

check:
    nixfmt --check flake.nix
    just --unstable --fmt --check
    shellcheck page.sh
    ruff format --check wave surprisal.py jepa.py
    ruff check wave surprisal.py jepa.py
    uv run --locked marimo check --strict wave/app.py surprisal.py jepa.py
    uv run --locked wave/app.py
    uv run --locked python surprisal.py
    uv run --locked python jepa.py
