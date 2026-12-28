# The commands for this repository.

export KUBECONFIG := justfile_directory() / ".." / "infra" / "kubeconfig"

# List the recipes
default:
    @just --list

# List the notebook slugs
list:
    @for path in notebooks/*.py; do basename "$path" .py; done

# Create or edit a notebook
edit notebook:
    bash scripts/page.sh edit {{ quote(notebook) }}

# Serve the WASM export of a notebook with live reload on http://127.0.0.1:8080
[arg("port", long)]
serve notebook slug="" port="8080":
    bash scripts/page.sh serve {{ quote(notebook) }} {{ quote(slug) }} {{ quote(port) }}

# Publish one page without a version or Git tag
deploy notebook slug="":
    bash scripts/page.sh deploy {{ quote(notebook) }} {{ quote(slug) }}

# Format every file (treefmt.toml). `just fmt --check` only reports.
fmt *flags:
    treefmt {{ if flags == "--check" { "--ci" } else { flags } }}

# Lint the scripts and the notebooks
lint:
    shellcheck scripts/*.sh
    ruff check notebooks
    uv run --locked marimo check --strict notebooks/*.py

# Run each notebook
test:
    for path in notebooks/*.py; do uv run --locked python "$path" || exit 1; done

# Everything: format check, lint, tests
check: (fmt "--check") lint test
