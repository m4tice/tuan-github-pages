# Tuan Nguyen — Central GitHub Pages Portfolio

Live URL: https://m4tice.github.io/tuan-github-pages/

This repository is the central portfolio and engineering showcase for **Tuan Nguyen (`m4tice`)**. At build time, a lightweight Python static site generator (`generator/`) shallow-clones curated public GitHub repositories via `git`, renders their Markdown documentation (rewriting relative images and source links automatically), optionally hosts static web demos verbatim, and combines everything with career highlights, skills, and experience into a responsive recruiter-facing site deployed to GitHub Pages.

## How It Works

- **Content & Curation (`content/`)**:
  - `content/profile.yml` — Hero positioning, bio, location, links, stats, and configurable `base_url`.
  - `content/projects.yml` — Curated manifest of public GitHub repos to pull (plus optional non-public case studies via `local_doc` and optional static web demos via `demo_dir`).
  - `content/skills.yml` — Skills & capabilities matrix linked to proof projects by slug.
  - `content/experience.yml` — Career timeline and impact highlights.
- **Generator (`generator/`)**:
  - Uses `git clone --depth 1` / `git fetch` into `.cache/repos/` (never committing third-party repo snapshots into this repo).
  - Enriches cards with GitHub metadata (primary language, topics, stars, last updated) with graceful offline fallback.
  - Copies relative images referenced by pulled READMEs into `_site/projects/<slug>/assets/` and rewrites relative file links to point to GitHub.
  - Supports a **hybrid content model**: rendered Markdown project pages by default, plus verbatim static demo hosting under `/demos/<slug>/` when `demo_dir` is set.
- **Automatic Sync & Deployment (`.github/workflows/deploy.yml`)**:
  - Runs tests, pulls all curated repos, builds `_site/`, and deploys to GitHub Pages on every push to `main`, daily via cron (`06:00 UTC`), or on manual `workflow_dispatch`.

## Quick Start (Local Development)

```bash
# 1. Create a virtual environment and install dependencies
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -e ".[dev]"

# 2. Run tests
pytest

# 3. Build and preview locally at http://127.0.0.1:8000/
python -m generator.cli serve
```

### Useful CLI Options

```bash
# Build with default base_url from content/profile.yml (/tuan-github-pages)
python -m generator.cli build

# Build for root hosting (e.g. custom domain or m4tice.github.io)
python -m generator.cli build --base-url ""

# Rebuild quickly using already-cached clones without hitting the network
python -m generator.cli build --no-fetch --no-metadata
```

## Adding or Updating Projects

Edit `content/projects.yml` and add an entry:

```yaml
  - slug: my-project
    title: My Project
    category: Backend & Systems
    featured: true
    repo: m4tice/my-project
    # Optional overrides:
    # branch: main
    # doc_path: docs/overview.md
    # demo_dir: demo        # hosted verbatim at /demos/my-project/
    # demo_entry: index.html
    tagline: One-line recruiter-friendly summary.
    highlights:
      - Key architectural or impact takeaway.
    skills: [Python, Docker]
```

For proprietary/company work you cannot open-source, omit `repo` and set `local_doc: case-studies/my-case-study.md` with a Markdown file under `content/case-studies/`.

## AI Assistant — Portfolio Manager

This repository includes a dedicated **Portfolio Manager** custom agent (`.github/agents/portfolio-manager.agent.md`), shared repository instructions (`.github/copilot-instructions.md`), and modular skills (`.github/skills/`) usable in VS Code Copilot Chat and GitHub Copilot CLI:

- **`register-project`** — Inspects a `m4tice` GitHub repo, audits static `demo_dir` subpath compatibility, updates `content/projects.yml` and `content/skills.yml`, and verifies the build.
- **`portfolio-audit`** — Compares `content/*.yml` against live `m4tice` GitHub repositories and provides prioritized consulting feedback to improve recruiter and founder conversion.
- **`career-narrative`** — Turns new achievements, roles, milestones, or private case studies into outcome-focused portfolio copy.


