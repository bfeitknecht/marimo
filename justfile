default:
    @just --list

page := trim_start_match(invocation_directory(), justfile_directory() + "/")

edit name=page:
    bash page.sh edit {{ quote(name) }}

preview name=page:
    bash page.sh preview {{ quote(name) }}

deploy name=page:
    bash page.sh deploy {{ quote(name) }}

check:
    nixfmt --check flake.nix
    just --unstable --fmt --check
    shellcheck page.sh
    ruff format --check wave
    ruff check wave
    uv run --locked marimo check --strict wave/app.py
    uv run --locked wave/app.py
