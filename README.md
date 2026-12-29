# Marimo pages

Each file in `notebooks/` is one page. The filename sets the URL slug.
For example, `notebooks/surprisal.py` publishes to `https://marimo.0xbf.ch/surprisal/`.
All notebooks share `pyproject.toml` and `uv.lock`.

## Develop

```nu
cd ~/Projects/marimo
just new study                # create a notebook in the editor
just serve surprisal          # the page, as visitors see it
just serve surprisal --edit   # the editor
just check                    # everything CI runs: format, lint, each notebook
```

Run servers in Rex:

```nu
rex new surprisal-edit --cwd (pwd) -- nix develop -c just serve surprisal --edit
rex new surprisal-serve --cwd (pwd) -- nix develop -c just serve surprisal
```

Use the editor URL from the Rex terminal. Open `http://127.0.0.1:8080/surprisal/`
on the preview host. The page loads again after you save the notebook.

Use `uv add` for dependencies.
Test the controls in the preview. The browser downloads Pyodide and packages
from external hosts. Some native Python packages cannot run in WebAssembly.
Use public URLs with CORS for data. The browser can read the notebook source.

## From Hub

Save the notebook at <https://marimohub.internal/>. Click **Deploy** in the
header. Pick the project and notebook. Check the page name and click **Deploy**.
For example, `mnist-study` becomes `https://marimo.0xbf.ch/mnist-study/`.
This publishes the latest saved code. Workspace files stay in Hub.

## From a local file

Pass a slug or a Python notebook path. An optional second argument overrides
the page name.

```nu
just publish surprisal
just publish ~/Projects/study.py mnist-study
```

Like `exhib`, the justfile sets `KUBECONFIG` to `../infra/kubeconfig`.
Deployment checks cluster access before export. It needs `pods/exec`
access in `marimo`.

If the file is missing or the certificate expires, renew it from this
checkout. The infra flake supplies `topf` and `sops`.

```nu
nu -c 'cd ../infra/talos; umask rwx------ | ignore; let cfg = (nix develop .. -c topf kubeconfig); $cfg | save -f ../kubeconfig'
```

The command checks the upload before it replaces the page. It does not
create a version or Git tag.

The public directory at <https://marimo.0xbf.ch/> lists all published pages.

## License

[MIT](LICENSE).
