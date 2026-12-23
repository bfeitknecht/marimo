# Marimo pages

Each folder holds one page. Its name sets the public address.
For example, `mnist-study/app.py` becomes `https://mnist-study.0xbf.ch`.

```nu
cd ~/Projects/marimo
direnv allow
mkdir mnist-study
cp ~/Projects/study.py mnist-study/app.py
cd mnist-study
rex new mnist-edit --cwd (pwd) -- nix develop -c just edit
```

Use the URL with the token from the Rex terminal. For a new notebook,
skip the copy step. Use `uv add` for local Python dependencies.

```nu
rex new mnist-preview --cwd (pwd) -- nix develop -c just preview
```

Open `http://127.0.0.1:8080` on the preview host. Restart the preview after edits.
Check the controls here. The browser downloads Pyodide and packages from
external hosts. Some native Python packages cannot run in WebAssembly.
Use public URLs with CORS for data. The browser can read the notebook source.

## Publish

Use the cluster context with access to `whimsy`. Sign in to GHCR with
package write access. On macOS, use `docker` in place of `podman`.

```nu
podman login ghcr.io -u bfeitknecht
just deploy
```

Run `just deploy` again to update the same URL. The command builds a
static Caddy image from a fresh export. It pushes the image to GHCR.
Knative creates a revision and scales it to zero when idle.

From the repository root, pass the folder name: `just preview wave` or
`just deploy mnist-study`. Run `just check` to check the tools and example.
