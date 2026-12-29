# marimo

The knot is `origin`. Push only there. GitHub is a mirror.

## Boundaries

- Each file in `notebooks/` is one page. The filename is the public URL. Renaming a file moves the page.
- Visitors can read the notebook source. Never put a secret or private data in it.
- Notebooks run in WebAssembly. Use packages that Pyodide supports. Add them with `uv add`.
- `just publish` and `just admin` use the live site. Run them only on request.

## Finish

- Run `just fmt`, then `just check`. It runs each notebook.
- Test the controls with `just serve <slug>`.
