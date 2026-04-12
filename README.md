# python-github-pages
Minimal demonstration for hosting static web pages using GitHub Pages.

Live demo: https://m4tice.github.io/python-github-pages/

Overview
--------
This repository contains a small set of example static pages and a lightweight base template to demonstrate previewing and publishing sites with GitHub Pages.

Repository structure
--------------------
- examples/
	- about.html
	- home.html
	- clock.html
	- digital.html
	- clock.css
- ui/
	- base/
		- base.html
		- base.css

Quick start (preview locally)
----------------------------
1. Open a terminal in the project root.
2. Run a simple static server:

```bash
python -m http.server 8000
```

3. Open http://localhost:8000/examples/home.html in your browser.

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
