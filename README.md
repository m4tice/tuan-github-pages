# python-github-pages
Minimal demonstration for hosting static web pages using GitHub Pages.

Root URL: https://m4tice.github.io/python-github-pages/

Overview
--------
This repository contains a small set of example static pages and a lightweight base template to demonstrate previewing and publishing sites with GitHub Pages.

Quick start (preview locally)
----------------------------
1. Open this project in Visual Studio Code.
2. Install the Live Server extension (by Ritwick Dey) if you don't already have it.
![Open with Live Server](assets/vscode-extension-live-server.png)
3. In the Explorer, open `examples/home.html`, then right-click and choose "Open with Live Server".
4. Live Server will open a local preview (commonly at http://127.0.0.1:5500/examples/home.html).

Quick access
----------------------------
1. [iPhone GUI](https://m4tice.github.io/python-github-pages/ui/base/base.html)
2. [Digital clock](https://m4tice.github.io/python-github-pages/examples/digital.html)

Deploying with GitHub Pages
--------------------------
- Option A — `docs/` folder: copy the contents of `examples/` into a `docs/` folder on `main`, then enable GitHub Pages in repository settings (Source: `main`/`docs`).
- Option B — `gh-pages` branch: publish the `examples/` build to a `gh-pages` branch or use a CI workflow (GitHub Actions) to deploy automatically.

Contributing
------------
- Add or update example pages under `examples/`.
- Update shared layout and styles in `ui/base/`.
- Open a pull request with your changes.

Notes
-----
- This project is intentionally minimal — feel free to adapt the examples as a starting point for your own static site.
