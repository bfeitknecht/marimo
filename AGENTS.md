# marimo

The knot is `origin`. Push only there.

## Boundaries

- Each file in `notebooks/` is one page. The filename is the public URL. Renaming a file moves the page.
- Visitors can read the notebook source. Never put a secret or private data in it.
- Notebooks run in WebAssembly. Use packages that Pyodide supports. Add them with `uv add`.
- `just deploy` changes the live site. Run it only on request.

## Finish

- Run `just fmt`, then `just check`. It runs each notebook.
- Test the controls with `just serve <slug>`.
