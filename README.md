# Marimo pages

## From Hub

Save the notebook at <https://marimohub.internal/>. Click **Deploy** in the
header. Pick the project and notebook. Check the page name and click **Deploy**.
For example, `mnist-study` becomes `https://marimo.0xbf.ch/mnist-study/`.
This publishes the latest saved code. Workspace files stay in Hub.

## From a local file

Use this checkout for all notebooks. Pass any Python notebook path.
The filename sets the page name. An optional second argument overrides it.

```nu
cd ~/Projects/marimo
direnv allow
just deploy ~/Projects/study.py mnist-study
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

## Local development

```nu
rex new mnist-edit --cwd (pwd) -- nix develop -c just edit ~/Projects/study.py
rex new mnist-preview --cwd (pwd) -- nix develop -c just preview ~/Projects/study.py mnist-study
```

Use the editor URL from the Rex terminal. Use `uv add` for local dependencies.
Open `http://127.0.0.1:8080/mnist-study/` on the preview host. Restart the preview after edits.
Check the controls here. The browser downloads Pyodide and packages from
external hosts. Some native Python packages cannot run in WebAssembly.
Use public URLs with CORS for data. The browser can read the notebook source.

The public directory at <https://marimo.0xbf.ch/> lists all published pages.
For a folder with `app.py`, pass its name: `just preview wave`.
Run `just check` to check the tools and example.
